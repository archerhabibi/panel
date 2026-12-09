import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Command, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from '@/components/ui/command'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'
import type { BaseHost } from '@/service/api'
import { X } from 'lucide-react'
import { useMemo } from 'react'
import { useTranslation } from 'react-i18next'

type HostOption = BaseHost & { id: number }

interface GroupHostsFieldProps {
  value: number[]
  onChange: (ids: number[]) => void
  hosts: BaseHost[] | undefined
  isLoading: boolean
}

/**
 * Picks the hosts of a group. Hosts are listed under the inbound they belong to, and a whole inbound's hosts can be
 * selected at once. A host without an inbound is never served, so it is not offered.
 */
export default function GroupHostsField({ value, onChange, hosts, isLoading }: GroupHostsFieldProps) {
  const { t } = useTranslation()

  const hostsByInbound = useMemo(() => {
    const byInbound = new Map<string, HostOption[]>()
    for (const host of hosts ?? []) {
      if (host.id == null || !host.inbound_tag) continue
      const list = byInbound.get(host.inbound_tag) ?? []
      list.push(host as HostOption)
      byInbound.set(host.inbound_tag, list)
    }
    return [...byInbound.entries()].sort(([a], [b]) => a.localeCompare(b))
  }, [hosts])

  const remarkById = useMemo(() => {
    const remarks = new Map<number, string>()
    for (const host of hosts ?? []) {
      if (host.id != null) remarks.set(host.id, host.remark)
    }
    return remarks
  }, [hosts])

  const selected = useMemo(() => new Set(value), [value])

  const toggleHost = (id: number) => onChange(selected.has(id) ? value.filter(current => current !== id) : [...value, id])

  const toggleInbound = (inboundHosts: HostOption[]) => {
    const ids = inboundHosts.map(host => host.id)
    const allSelected = ids.every(id => selected.has(id))
    onChange(allSelected ? value.filter(id => !ids.includes(id)) : [...value, ...ids.filter(id => !selected.has(id))])
  }

  return (
    <div className="space-y-2">
      <Command className="rounded-md border">
        <CommandInput placeholder={t('group.searchHosts', { defaultValue: 'Search hosts...' })} disabled={isLoading} />
        <CommandList dir="ltr" className="max-h-52">
          {isLoading ? (
            <div className="space-y-2 px-2 py-3">
              {Array.from({ length: 4 }).map((_, index) => (
                <div key={index} className="flex items-center gap-2">
                  <Skeleton className="h-4 w-4 rounded-sm" />
                  <Skeleton className="h-4 w-full max-w-[220px]" />
                </div>
              ))}
            </div>
          ) : (
            <>
              <CommandEmpty>{t('group.noHostsFound', { defaultValue: 'No hosts found' })}</CommandEmpty>
              {hostsByInbound.map(([inbound, inboundHosts]) => {
                const allSelected = inboundHosts.every(host => selected.has(host.id))
                return (
                  <CommandGroup
                    key={inbound}
                    heading={
                      <div className="flex items-center justify-between gap-2">
                        <span className="truncate font-mono">{inbound}</span>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          className="h-6 px-2 text-xs"
                          onMouseDown={event => event.preventDefault()}
                          onClick={() => toggleInbound(inboundHosts)}
                        >
                          {allSelected ? t('deselectAll') : t('selectAll')}
                        </Button>
                      </div>
                    }
                  >
                    {inboundHosts.map(host => (
                      <CommandItem key={host.id} value={`${host.remark} ${(host.address ?? []).join(' ')} ${inbound} #${host.id}`} onSelect={() => toggleHost(host.id)}>
                        <div className={cn('mr-2 h-4 w-4 shrink-0 rounded-sm border', selected.has(host.id) ? 'border-primary bg-primary' : 'border-muted')} />
                        <span className="min-w-0 flex-1 truncate">{host.remark}</span>
                        <span className="text-muted-foreground ml-2 max-w-[40%] truncate text-xs">{(host.address ?? []).join(', ')}</span>
                        {host.is_disabled && (
                          <Badge variant="outline" className="ml-2 shrink-0">
                            {t('disabled', { defaultValue: 'Disabled' })}
                          </Badge>
                        )}
                      </CommandItem>
                    ))}
                  </CommandGroup>
                )
              })}
            </>
          )}
        </CommandList>
      </Command>
      <div className="flex flex-wrap gap-2">
        {value.map(id => (
          <Badge key={id} variant="secondary" className="flex items-center gap-1">
            {remarkById.get(id) ?? `#${id}`}
            <X className="h-3 w-3 cursor-pointer" onClick={() => onChange(value.filter(current => current !== id))} />
          </Badge>
        ))}
      </div>
    </div>
  )
}
