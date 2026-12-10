#!/usr/bin/env bash
# Switch an installed PasarGuard panel to the host-based groups fork, or back.
#   host-groups.sh install     (default; also used to update the fork)
#   host-groups.sh rollback    back to the official v5.6.0 image
set -euo pipefail

IMAGE="ghcr.io/archerhabibi/panel:host-groups"
OFFICIAL="pasarguard/panel:v5.6.0"
OFFICIAL_REVISION="1a2b3c4d5e6f"
APP_DIR="${APP_DIR:-/opt/pasarguard}"
COMPOSE_FILE="$APP_DIR/docker-compose.yml"
IMAGE_LINE='^([[:space:]]*image:[[:space:]]*)["'\'']?(pasarguard/panel|ghcr\.io/archerhabibi/panel)([:@][^"'\''[:space:]]*)?["'\'']?[[:space:]]*$'

die() { echo "ERROR: $*" >&2; exit 1; }
say() { echo "==> $*"; }
dc() { docker compose --project-directory "$APP_DIR" -f "$COMPOSE_FILE" "$@"; }
set_image() { sed -E -i "s#${IMAGE_LINE}#\1$1#" "$COMPOSE_FILE"; }

backup() {
    command -v pasarguard >/dev/null || die "the 'pasarguard' command is missing, cannot back up. Nothing was changed."
    say "backing up"
    cp -a "$COMPOSE_FILE" "$SAVED"
    pasarguard backup </dev/null || die "backup failed. Nothing was changed."
}

restart() {
    local before
    before=$(dc ps -q "$SERVICE")
    dc up -d
    if [ "$before" = "$(dc ps -q "$SERVICE")" ]; then
        say "already up to date, the panel was not restarted"
        return 0
    fi
    say "waiting for the panel to start"
    for _ in $(seq 60); do
        if dc logs "$SERVICE" 2>/dev/null | grep "Application startup complete" >/dev/null; then
            return 0
        fi
        sleep 3
    done
    dc logs --tail 40 "$SERVICE"
    die "the panel did not start. Previous compose file: $SAVED"
}

main() {
    local action="${1:-install}" revision
    [ "$(id -u)" -eq 0 ] || die "run as root (sudo)"
    [ -f "$COMPOSE_FILE" ] || die "PasarGuard is not installed ($COMPOSE_FILE is missing). Install it first."
    grep -E "$IMAGE_LINE" "$COMPOSE_FILE" >/dev/null || die "no PasarGuard panel image line found in $COMPOSE_FILE"
    SERVICE=""
    for name in panel pasarguard; do
        if dc config --services | grep -x "$name" >/dev/null; then SERVICE="$name"; break; fi
    done
    [ -n "$SERVICE" ] || die "panel service not found in $COMPOSE_FILE"
    SAVED="$COMPOSE_FILE.bak-$(date +%Y%m%d-%H%M%S)"
    [ -n "$(dc ps -q --status running "$SERVICE")" ] || die "the panel is not running. Start it first: pasarguard up"

    case "$action" in
    install)
        say "downloading $IMAGE"
        docker pull -q "$IMAGE" >/dev/null

        say "checking that the current database is compatible"
        revision=$(dc exec -T "$SERVICE" python -m alembic current 2>/dev/null | grep -oE '^[0-9a-f]{12}' | head -n 1) ||
            die "could not read the database revision. Nothing was changed."
        docker run --rm --entrypoint python "$IMAGE" -m alembic history | grep -- "-> $revision" >/dev/null ||
            die "database revision $revision is unknown to this fork (based on v5.6.0). Nothing was changed."

        backup
        set_image "$IMAGE"
        restart
        say "done. Host-based groups are enabled."
        ;;
    rollback)
        grep "ghcr.io/archerhabibi/panel" "$COMPOSE_FILE" >/dev/null || die "this panel is not running the fork"
        backup
        say "removing the host selection table (groups made only of hosts become empty)"
        dc exec -T "$SERVICE" python -m alembic downgrade "$OFFICIAL_REVISION"
        set_image "$OFFICIAL"
        restart
        say "done. The panel runs $OFFICIAL."
        ;;
    *)
        die "usage: host-groups.sh [install|rollback]"
        ;;
    esac
}

# Everything runs from main so that a partly downloaded script does nothing.
main "$@"
