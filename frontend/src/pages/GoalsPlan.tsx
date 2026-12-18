import { useEffect, useMemo, useState } from 'react'

import { motion } from 'framer-motion'
import { Loader2, Pencil, Plus, Trash2 } from 'lucide-react'
import { toast } from 'sonner'

import { goalsApi, type GoalCardResponse } from '@/api/goals.api'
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
import { Card, CardContent } from '@/components/ui/card'

interface GoalFormState {
  title: string
  goalItemsText: string
}

function emptyForm(): GoalFormState {
  return {
    title: '',
    goalItemsText: '',
  }
}

function itemsToText(items: string[]) {
  return items.join('\n')
}

function textToItems(text: string) {
  return text
    .split(/\r?\n/)
    .map((item) => item.trim())
    .filter(Boolean)
}

export default function GoalsPlan() {
  const [goals, setGoals] = useState<GoalCardResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [formOpen, setFormOpen] = useState(false)
  const [editingGoal, setEditingGoal] = useState<GoalCardResponse | null>(null)
  const [form, setForm] = useState<GoalFormState>(emptyForm())
  const [saving, setSaving] = useState(false)
  const [deleteTarget, setDeleteTarget] = useState<GoalCardResponse | null>(null)
  const [deleting, setDeleting] = useState(false)

  const sortedGoals = useMemo(() => {
    return [...goals].sort((a, b) => a.sort_order - b.sort_order)
  }, [goals])

  const loadGoals = async (showSpinner = true) => {
    if (showSpinner) setLoading(true)
    else setRefreshing(true)

    try {
      const data = await goalsApi.getAll()
      setGoals(data)
      setError(null)
    } catch (loadError) {
      const message = loadError instanceof Error ? loadError.message : 'Failed to load goals'
      setError(message)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => {
    void loadGoals(true)
  }, [])

  const openCreateDialog = () => {
    setEditingGoal(null)
    setForm(emptyForm())
    setFormOpen(true)
  }

  const openEditDialog = (goal: GoalCardResponse) => {
    setEditingGoal(goal)
    setForm({
      title: goal.title,
      goalItemsText: itemsToText(goal.goal_items),
    })
    setFormOpen(true)
  }

  const submitGoal = async () => {
    const title = form.title.trim()
    const goalItems = textToItems(form.goalItemsText)

    if (!title) {
      toast.error('Title is required')
      return
    }
    if (goalItems.length === 0 && title.toLowerCase() !== '---- life') {
      toast.error('Add at least one goal item, or use ---- Life for the empty future card.')
      return
    }

    setSaving(true)
    try {
      if (editingGoal) {
        await goalsApi.update(editingGoal.id, {
          title,
          goal_items: goalItems,
        })
        toast.success('Goal card updated')
      } else {
        await goalsApi.create({
          title,
          goal_items: goalItems,
        })
        toast.success('Goal card created')
      }
      setFormOpen(false)
      setEditingGoal(null)
      setForm(emptyForm())
      await loadGoals(false)
    } catch (submitError) {
      const message = submitError instanceof Error ? submitError.message : 'Failed to save goal'
      toast.error(message)
    } finally {
      setSaving(false)
    }
  }

  const confirmDelete = (goal: GoalCardResponse) => {
    setDeleteTarget(goal)
  }

  const executeDelete = async () => {
    if (!deleteTarget) return
    setDeleting(true)
    try {
      await goalsApi.delete(deleteTarget.id)
      toast.success('Goal card deleted')
      setDeleteTarget(null)
      await loadGoals(false)
    } catch (deleteError) {
      const message = deleteError instanceof Error ? deleteError.message : 'Failed to delete goal'
      toast.error(message)
    } finally {
      setDeleting(false)
    }
  }

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.05 },
    },
  } as const

  const item = {
    hidden: { opacity: 0, y: 10 },
    show: { opacity: 1, y: 0, transition: { duration: 0.25, ease: 'easeOut' as const } },
  } as const

  return (
    <div className="space-y-8">
      <div className="space-y-3 text-center">
        <h1 className="text-3xl md:text-4xl font-display font-semibold tracking-tight text-text-primary">
          MY Life Goals and Plan
        </h1>
        <p className="text-sm md:text-base text-text-secondary">
          I will soon achieve it.
        </p>
      </div>

      <div className="flex items-center justify-between gap-3">
        <p className="text-sm text-text-muted">
          {sortedGoals.length} goal card{sortedGoals.length === 1 ? '' : 's'}
        </p>
        <div className="flex items-center gap-2">
          {refreshing && <Loader2 size={16} className="animate-spin text-text-muted" />}
          <Button variant="outline" size="sm" onClick={() => void loadGoals(false)}>
            Refresh
          </Button>
          <Button size="sm" className="gap-1.5" onClick={openCreateDialog}>
            <Plus size={14} />
            Add Goal
          </Button>
        </div>
      </div>

      {loading ? (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {Array.from({ length: 6 }).map((_, index) => (
            <Card key={index} className="border-border-hairline bg-bg-panel">
              <CardContent className="p-5 space-y-4">
                <Skeleton className="h-6 w-24" />
                <div className="space-y-3">
                  <Skeleton className="h-4 w-full" />
                  <Skeleton className="h-4 w-5/6" />
                  <Skeleton className="h-4 w-4/6" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : error ? (
        <Card className="border-accent-critical/30 bg-accent-critical/5">
          <CardContent className="p-5 flex items-center justify-between gap-4">
            <div>
              <p className="font-medium text-text-primary">Failed to load goals</p>
              <p className="text-sm text-text-secondary mt-1">{error}</p>
            </div>
            <Button variant="outline" onClick={() => void loadGoals(true)}>
              Retry
            </Button>
          </CardContent>
        </Card>
      ) : sortedGoals.length === 0 ? (
        <Card className="border-border-hairline bg-bg-panel">
          <CardContent className="p-8 text-center space-y-4">
            <div className="mx-auto w-12 h-12 rounded-full bg-accent-signal/10 flex items-center justify-center text-accent-signal">
              <Plus size={18} />
            </div>
            <div className="space-y-1">
              <p className="text-lg font-medium text-text-primary">No goal cards yet</p>
              <p className="text-sm text-text-secondary">
                Create your first goal card to start planning the next chapter.
              </p>
            </div>
            <Button onClick={openCreateDialog}>Add Goal Card</Button>
          </CardContent>
        </Card>
      ) : (
        <motion.div
          variants={container}
          initial="hidden"
          animate="show"
          className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3"
        >
          {sortedGoals.map((goal) => (
            <motion.div key={goal.id} variants={item}>
              <Card className="h-full border-border-hairline bg-bg-panel shadow-sm hover:shadow-md transition-shadow">
                <CardContent className="p-5 flex h-full flex-col gap-4">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <h2 className="text-xl font-display font-semibold tracking-tight text-text-primary">
                        {goal.title}
                      </h2>
                      <p className="text-xs uppercase tracking-[0.2em] text-text-muted mt-1">
                        Goal Plan
                      </p>
                    </div>
                  </div>

                  <div className="flex-1 space-y-2">
                    {goal.goal_items.length === 0 ? (
                      <p className="text-sm text-text-muted italic">
                        This card is ready for future goals.
                      </p>
                    ) : (
                      <ul className="space-y-2 text-sm text-text-secondary">
                        {goal.goal_items.map((itemText) => (
                          <li key={itemText} className="flex gap-2">
                            <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-accent-signal shrink-0" />
                            <span>{itemText}</span>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>

                  <div className="flex items-center justify-end gap-2 pt-2 border-t border-border-hairline/60">
                    <Button
                      variant="ghost"
                      size="sm"
                      className="gap-1.5"
                      onClick={() => openEditDialog(goal)}
                    >
                      <Pencil size={14} />
                      Edit
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="gap-1.5 text-accent-critical hover:text-accent-critical"
                      onClick={() => confirmDelete(goal)}
                    >
                      <Trash2 size={14} />
                      Delete
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </motion.div>
      )}

      <Dialog open={formOpen} onOpenChange={setFormOpen}>
        <DialogContent className="sm:max-w-2xl">
          <DialogHeader>
            <DialogTitle>{editingGoal ? 'Edit Goal Card' : 'Create Goal Card'}</DialogTitle>
            <DialogDescription>
              Update the card heading and list the goals one per line.
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="goal-title">Heading</Label>
              <Input
                id="goal-title"
                placeholder="e.g. 2026"
                value={form.title}
                onChange={(e) => setForm((current) => ({ ...current, title: e.target.value }))}
                autoFocus
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="goal-items">Goal Items</Label>
              <Textarea
                id="goal-items"
                placeholder="Write one goal per line"
                rows={8}
                value={form.goalItemsText}
                onChange={(e) =>
                  setForm((current) => ({ ...current, goalItemsText: e.target.value }))
                }
              />
              <p className="text-xs text-text-muted">
                Empty lines are ignored. Leave this blank for an empty future-life card.
              </p>
            </div>
          </div>

          <DialogFooter>
            <Button variant="ghost" onClick={() => setFormOpen(false)}>
              Cancel
            </Button>
            <Button onClick={submitGoal} disabled={saving}>
              {saving ? 'Saving...' : editingGoal ? 'Update' : 'Create'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={Boolean(deleteTarget)} onOpenChange={(open) => !open && setDeleteTarget(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete goal card?</DialogTitle>
            <DialogDescription>
              This will permanently delete{' '}
              <span className="font-medium text-text-primary">
                {deleteTarget?.title}
              </span>
              .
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
