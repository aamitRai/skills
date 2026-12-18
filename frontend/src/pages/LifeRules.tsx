import { useEffect, useMemo, useState } from 'react'

import { Loader2, Pencil, Plus, Search, Trash2 } from 'lucide-react'
import { toast } from 'sonner'

import { lifeRulesApi, type LifeRuleResponse } from '@/api/lifeRules.api'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Skeleton } from '@/components/ui/skeleton'
import { Textarea } from '@/components/ui/textarea'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Card, CardContent } from '@/components/ui/card'

const RULE_CATEGORIES = [
  'Discipline',
  'Mindset',
  'Career',
  'Health',
  'Money',
  'Relationships',
  'Time',
] as const

interface LifeRuleFormState {
  title: string
  description: string
  category: string
}

function emptyForm(): LifeRuleFormState {
  return {
    title: '',
    description: '',
    category: '',
  }
}

function matchesSearch(rule: LifeRuleResponse, query: string) {
  if (!query.trim()) return true
  const lower = query.toLowerCase()
  return (
    rule.title.toLowerCase().includes(lower) ||
    rule.description.toLowerCase().includes(lower)
  )
}

export default function LifeRules() {
  const [rules, setRules] = useState<LifeRuleResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [categoryFilter, setCategoryFilter] = useState<string>('all')
  const [formOpen, setFormOpen] = useState(false)
  const [editingRule, setEditingRule] = useState<LifeRuleResponse | null>(null)
  const [form, setForm] = useState<LifeRuleFormState>(emptyForm())
  const [saving, setSaving] = useState(false)
  const [deleteTarget, setDeleteTarget] = useState<LifeRuleResponse | null>(null)
  const [deleting, setDeleting] = useState(false)

  const filteredRules = useMemo(() => {
    return [...rules]
      .filter((rule) => categoryFilter === 'all' || rule.category === categoryFilter)
      .filter((rule) => matchesSearch(rule, search))
      .sort((a, b) => a.sort_order - b.sort_order)
  }, [rules, categoryFilter, search])

  const loadRules = async (showSpinner = true) => {
    if (showSpinner) setLoading(true)
    else setRefreshing(true)

    try {
      const data = await lifeRulesApi.getAll()
      setRules(data)
      setError(null)
    } catch (loadError) {
      const message = loadError instanceof Error ? loadError.message : 'Failed to load life rules'
      setError(message)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => {
    void loadRules(true)
  }, [])

  const openCreateDialog = () => {
    setEditingRule(null)
    setForm(emptyForm())
    setFormOpen(true)
  }

  const openEditDialog = (rule: LifeRuleResponse) => {
    setEditingRule(rule)
    setForm({
      title: rule.title,
      description: rule.description,
      category: rule.category,
    })
    setFormOpen(true)
  }

  const submitRule = async () => {
    const title = form.title.trim()
    const description = form.description.trim()

    if (!title || !description) {
      toast.error('Title and description are required')
      return
    }

    setSaving(true)
    try {
      if (editingRule) {
        await lifeRulesApi.update(editingRule.id, {
          title,
          description,
          category: form.category || null,
        })
        toast.success('Life rule updated')
      } else {
        await lifeRulesApi.create({
          title,
          description,
          category: form.category || null,
        })
        toast.success('Life rule created')
      }
      setFormOpen(false)
      setEditingRule(null)
      setForm(emptyForm())
      await loadRules(false)
    } catch (submitError) {
      const message = submitError instanceof Error ? submitError.message : 'Failed to save rule'
      toast.error(message)
    } finally {
      setSaving(false)
    }
  }

  const executeDelete = async () => {
    if (!deleteTarget) return
    setDeleting(true)
    try {
      await lifeRulesApi.delete(deleteTarget.id)
      toast.success('Life rule deleted')
      setDeleteTarget(null)
      await loadRules(false)
    } catch (deleteError) {
      const message = deleteError instanceof Error ? deleteError.message : 'Failed to delete rule'
      toast.error(message)
    } finally {
      setDeleting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-semibold text-text-primary">Life Rules</h1>
          <p className="text-sm text-text-secondary mt-1">
            My principles for a better, stronger and happier life.
          </p>
        </div>
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2">
          <div className="relative">
            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search life rules..."
              className="pl-9 w-full sm:w-72 h-9"
            />
          </div>
          {refreshing && <Loader2 size={16} className="animate-spin self-center text-text-muted" />}
          <Button size="sm" className="gap-1.5" onClick={openCreateDialog}>
            <Plus size={14} />
            Add Rule
          </Button>
        </div>
      </div>

      <div className="flex items-center gap-2 flex-wrap">
        <span className="text-xs uppercase tracking-wider text-text-muted">Category</span>
        {['all', ...RULE_CATEGORIES].map((category) => (
          <Badge
            key={category}
            variant={categoryFilter === category ? 'signal' : 'secondary'}
            className="cursor-pointer text-xs"
            onClick={() => setCategoryFilter(category)}
          >
            {category === 'all' ? 'All' : category}
          </Badge>
        ))}
      </div>

      {loading ? (
        <div className="space-y-3">
          {Array.from({ length: 4 }).map((_, index) => (
            <Card key={index} className="border-border-hairline bg-bg-panel">
              <CardContent className="p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <Skeleton className="h-6 w-32" />
                  <Skeleton className="h-5 w-20" />
                </div>
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-5/6" />
              </CardContent>
            </Card>
          ))}
        </div>
      ) : error ? (
        <Card className="border-accent-critical/30 bg-accent-critical/5">
          <CardContent className="p-5 flex items-center justify-between gap-4">
            <div>
              <p className="font-medium text-text-primary">Failed to load life rules</p>
              <p className="text-sm text-text-secondary mt-1">{error}</p>
            </div>
            <Button variant="outline" onClick={() => void loadRules(true)}>
              Retry
            </Button>
          </CardContent>
        </Card>
      ) : filteredRules.length === 0 ? (
        <Card className="border-border-hairline bg-bg-panel">
          <CardContent className="p-8 text-center space-y-4">
            <div className="mx-auto w-12 h-12 rounded-full bg-accent-signal/10 flex items-center justify-center text-accent-signal">
              <Plus size={18} />
            </div>
            <div className="space-y-1">
              <p className="text-lg font-medium text-text-primary">No life rules yet.</p>
              <p className="text-sm text-text-secondary">
                Add the principles you want to live by.
              </p>
            </div>
            <Button onClick={openCreateDialog}>Add Rule</Button>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-3">
          {filteredRules.map((rule) => (
            <Card key={rule.id} className="border-border-hairline bg-bg-panel shadow-sm">
              <CardContent className="p-4 lg:p-5">
                <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
                  <div className="flex gap-4">
                    <div className="w-12 h-12 rounded-xl bg-accent-signal/10 text-accent-signal flex items-center justify-center font-display font-semibold">
                      {String(rule.sort_order + 1).padStart(2, '0')}
                    </div>
                    <div className="space-y-2">
                      <div className="flex flex-wrap items-center gap-2">
                        <h2 className="text-lg font-semibold text-text-primary">{rule.title}</h2>
                        <Badge variant="secondary">{rule.category || 'General'}</Badge>
                      </div>
                      <p className="text-sm text-text-secondary leading-6 max-w-3xl">
                        {rule.description}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 lg:pt-1">
                    <Button variant="ghost" size="sm" className="gap-1.5" onClick={() => openEditDialog(rule)}>
                      <Pencil size={14} />
                      Edit
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="gap-1.5 text-accent-critical hover:text-accent-critical"
                      onClick={() => setDeleteTarget(rule)}
                    >
                      <Trash2 size={14} />
                      Delete
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <Dialog open={formOpen} onOpenChange={setFormOpen}>
        <DialogContent className="sm:max-w-xl">
          <DialogHeader>
            <DialogTitle>{editingRule ? 'Edit Life Rule' : 'Create Life Rule'}</DialogTitle>
            <DialogDescription>Keep the rule short, clear, and actionable.</DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="rule-title">Rule Title</Label>
              <Input
                id="rule-title"
                value={form.title}
                onChange={(e) => setForm((current) => ({ ...current, title: e.target.value }))}
                placeholder="Don't waste time"
                autoFocus
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="rule-description">Description</Label>
              <Textarea
                id="rule-description"
                rows={5}
                value={form.description}
                onChange={(e) => setForm((current) => ({ ...current, description: e.target.value }))}
                placeholder="Explain the principle behind the rule..."
              />
            </div>
            <div className="space-y-2">
              <Label>Category</Label>
              <Select
                value={form.category || '__none__'}
                onValueChange={(value) =>
                  setForm((current) => ({ ...current, category: value === '__none__' ? '' : value }))
                }
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select category" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="__none__">No category</SelectItem>
                  {RULE_CATEGORIES.map((category) => (
                    <SelectItem key={category} value={category}>
                      {category}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setFormOpen(false)}>
              Cancel
            </Button>
            <Button onClick={submitRule} disabled={saving}>
              {saving ? 'Saving...' : 'Save Rule'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={Boolean(deleteTarget)} onOpenChange={(open) => !open && setDeleteTarget(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Life Rule?</DialogTitle>
            <DialogDescription>
              Are you sure you want to delete this rule? This action cannot be undone.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setDeleteTarget(null)}>
              Cancel
            </Button>
            <Button variant="destructive" onClick={executeDelete} disabled={deleting}>
              {deleting ? 'Deleting...' : 'Delete'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
