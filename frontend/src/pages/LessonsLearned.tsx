import { useEffect, useMemo, useState } from 'react'

import { format, parseISO } from 'date-fns'
import { Loader2, Lightbulb, Pencil, Plus, Search, Trash2 } from 'lucide-react'
import { toast } from 'sonner'

import { lessonsLearnedApi, type LessonLearnedResponse } from '@/api/lessonsLearned.api'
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

const LESSON_CATEGORIES = [
  'Discipline',
  'Mindset',
  'Career',
  'Health',
  'Money',
  'Relationships',
  'Time',
] as const

interface LessonFormState {
  title: string
  experience: string
  lesson: string
  category: string
  experienced_at: string
}

function emptyForm(): LessonFormState {
  return {
    title: '',
    experience: '',
    lesson: '',
    category: '',
    experienced_at: '',
  }
}

function matchesSearch(lesson: LessonLearnedResponse, query: string) {
  if (!query.trim()) return true
  const lower = query.toLowerCase()
  return (
    lesson.title.toLowerCase().includes(lower) ||
    lesson.experience.toLowerCase().includes(lower) ||
    lesson.lesson.toLowerCase().includes(lower)
  )
}

function formatLessonDate(value: string | null) {
  if (!value) return 'No date'
  return format(parseISO(value), 'd MMM yyyy')
}

export default function LessonsLearned() {
  const [lessons, setLessons] = useState<LessonLearnedResponse[]>([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [categoryFilter, setCategoryFilter] = useState<string>('all')
  const [formOpen, setFormOpen] = useState(false)
  const [editingLesson, setEditingLesson] = useState<LessonLearnedResponse | null>(null)
  const [form, setForm] = useState<LessonFormState>(emptyForm())
  const [saving, setSaving] = useState(false)
  const [deleteTarget, setDeleteTarget] = useState<LessonLearnedResponse | null>(null)
  const [deleting, setDeleting] = useState(false)

  const filteredLessons = useMemo(() => {
    return [...lessons]
      .filter((lesson) => categoryFilter === 'all' || lesson.category === categoryFilter)
      .filter((lesson) => matchesSearch(lesson, search))
      .sort((a, b) => {
        const aDate = a.experienced_at ? parseISO(a.experienced_at) : new Date(0)
        const bDate = b.experienced_at ? parseISO(b.experienced_at) : new Date(0)
        return bDate.getTime() - aDate.getTime() || b.updated_at.localeCompare(a.updated_at)
      })
  }, [lessons, categoryFilter, search])

  const loadLessons = async (showSpinner = true) => {
    if (showSpinner) setLoading(true)
    else setRefreshing(true)

    try {
      const data = await lessonsLearnedApi.getAll()
      setLessons(data)
      setError(null)
    } catch (loadError) {
      const message = loadError instanceof Error ? loadError.message : 'Failed to load lessons'
      setError(message)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => {
    void loadLessons(true)
  }, [])

  const openCreateDialog = () => {
    setEditingLesson(null)
    setForm(emptyForm())
    setFormOpen(true)
  }

  const openEditDialog = (lesson: LessonLearnedResponse) => {
    setEditingLesson(lesson)
    setForm({
      title: lesson.title,
      experience: lesson.experience,
      lesson: lesson.lesson,
      category: lesson.category,
      experienced_at: lesson.experienced_at ?? '',
    })
    setFormOpen(true)
  }

  const submitLesson = async () => {
    const title = form.title.trim()
    const experience = form.experience.trim()
    const lessonText = form.lesson.trim()

    if (!title || !experience || !lessonText) {
      toast.error('Title, experience, and lesson are required')
      return
    }

    setSaving(true)
    try {
      const payload = {
        title,
        experience,
        lesson: lessonText,
        category: form.category || null,
        experienced_at: form.experienced_at || null,
      }
      if (editingLesson) {
        await lessonsLearnedApi.update(editingLesson.id, payload)
        toast.success('Lesson updated')
      } else {
        await lessonsLearnedApi.create(payload)
        toast.success('Lesson saved')
      }
      setFormOpen(false)
      setEditingLesson(null)
      setForm(emptyForm())
      await loadLessons(false)
    } catch (submitError) {
      const message = submitError instanceof Error ? submitError.message : 'Failed to save lesson'
      toast.error(message)
    } finally {
      setSaving(false)
    }
  }

  const executeDelete = async () => {
    if (!deleteTarget) return
    setDeleting(true)
    try {
      await lessonsLearnedApi.delete(deleteTarget.id)
      toast.success('Lesson deleted')
      setDeleteTarget(null)
      await loadLessons(false)
    } catch (deleteError) {
      const message = deleteError instanceof Error ? deleteError.message : 'Failed to delete lesson'
      toast.error(message)
    } finally {
      setDeleting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-semibold text-text-primary">
            Lessons Learned
          </h1>
          <p className="text-sm text-text-secondary mt-1">
            Real experiences. Real lessons. So I don't forget.
          </p>
        </div>
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2">
          <div className="relative">
            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search lessons..."
              className="pl-9 w-full sm:w-72 h-9"
            />
          </div>
          {refreshing && <Loader2 size={16} className="animate-spin self-center text-text-muted" />}
          <Button size="sm" className="gap-1.5" onClick={openCreateDialog}>
            <Plus size={14} />
            Add Lesson
          </Button>
        </div>
      </div>

      <div className="flex items-center gap-2 flex-wrap">
        <span className="text-xs uppercase tracking-wider text-text-muted">Category</span>
        {['all', ...LESSON_CATEGORIES].map((category) => (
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
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {Array.from({ length: 6 }).map((_, index) => (
            <Card key={index} className="border-border-hairline bg-bg-panel">
              <CardContent className="p-5 space-y-4">
                <div className="flex items-center justify-between gap-3">
                  <Skeleton className="h-6 w-32" />
                  <Skeleton className="h-5 w-20" />
                </div>
                <Skeleton className="h-4 w-5/6" />
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-4/6" />
              </CardContent>
            </Card>
          ))}
        </div>
      ) : error ? (
        <Card className="border-accent-critical/30 bg-accent-critical/5">
          <CardContent className="p-5 flex items-center justify-between gap-4">
            <div>
              <p className="font-medium text-text-primary">Failed to load lessons</p>
              <p className="text-sm text-text-secondary mt-1">{error}</p>
            </div>
            <Button variant="outline" onClick={() => void loadLessons(true)}>
              Retry
            </Button>
          </CardContent>
        </Card>
      ) : filteredLessons.length === 0 ? (
        <Card className="border-border-hairline bg-bg-panel">
          <CardContent className="p-8 text-center space-y-4">
            <div className="mx-auto w-12 h-12 rounded-full bg-accent-signal/10 flex items-center justify-center text-accent-signal">
              <Lightbulb size={18} />
            </div>
            <div className="space-y-1">
              <p className="text-lg font-medium text-text-primary">No lessons recorded yet.</p>
              <p className="text-sm text-text-secondary">
                Life teaches. Don't let the lessons disappear.
              </p>
            </div>
            <Button onClick={openCreateDialog}>Add Lesson</Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {filteredLessons.map((lesson) => (
            <Card key={lesson.id} className="h-full border-border-hairline bg-bg-panel shadow-sm">
              <CardContent className="p-5 space-y-4 h-full flex flex-col">
                <div className="flex items-start justify-between gap-3">
                  <div className="space-y-1">
                    <h2 className="text-lg font-semibold text-text-primary leading-tight">
                      {lesson.title}
                    </h2>
                    <p className="text-xs text-text-muted">
                      {formatLessonDate(lesson.experienced_at)}
                    </p>
                  </div>
                  <Badge variant="secondary">{lesson.category || 'General'}</Badge>
                </div>

                <div className="space-y-3 flex-1">
                  <div>
                    <p className="text-xs uppercase tracking-wider text-text-muted mb-1">What happened</p>
                    <p className="text-sm text-text-secondary leading-6">{lesson.experience}</p>
                  </div>
                  <div>
                    <p className="text-xs uppercase tracking-wider text-text-muted mb-1">What I learned</p>
                    <p className="text-sm text-text-secondary leading-6">{lesson.lesson}</p>
                  </div>
                </div>

                <div className="flex items-center justify-end gap-2 pt-2 border-t border-border-hairline/60">
                  <Button variant="ghost" size="sm" className="gap-1.5" onClick={() => openEditDialog(lesson)}>
                    <Pencil size={14} />
                    Edit
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="gap-1.5 text-accent-critical hover:text-accent-critical"
                    onClick={() => setDeleteTarget(lesson)}
                  >
                    <Trash2 size={14} />
                    Delete
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <Dialog open={formOpen} onOpenChange={setFormOpen}>
        <DialogContent className="sm:max-w-2xl">
          <DialogHeader>
            <DialogTitle>{editingLesson ? 'Edit Lesson' : 'Create Lesson'}</DialogTitle>
            <DialogDescription>
              Capture the experience, the reflection, and the lesson.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="lesson-title">Title</Label>
              <Input
                id="lesson-title"
                value={form.title}
                onChange={(e) => setForm((current) => ({ ...current, title: e.target.value }))}
                placeholder="Short-term pleasure can steal long-term progress"
                autoFocus
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="lesson-experience">What happened?</Label>
              <Textarea
                id="lesson-experience"
                rows={5}
                value={form.experience}
                onChange={(e) => setForm((current) => ({ ...current, experience: e.target.value }))}
                placeholder="Describe the experience..."
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="lesson-lesson">What I learned</Label>
              <Textarea
                id="lesson-lesson"
                rows={4}
                value={form.lesson}
                onChange={(e) => setForm((current) => ({ ...current, lesson: e.target.value }))}
                placeholder="Describe the lesson..."
              />
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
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
                    {LESSON_CATEGORIES.map((category) => (
                      <SelectItem key={category} value={category}>
                        {category}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="lesson-date">Experienced Date</Label>
                <Input
                  id="lesson-date"
                  type="date"
                  value={form.experienced_at}
                  onChange={(e) => setForm((current) => ({ ...current, experienced_at: e.target.value }))}
                />
              </div>
            </div>
          </div>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setFormOpen(false)}>
              Cancel
            </Button>
            <Button onClick={submitLesson} disabled={saving}>
              {saving ? 'Saving...' : 'Save Lesson'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={Boolean(deleteTarget)} onOpenChange={(open) => !open && setDeleteTarget(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Lesson?</DialogTitle>
            <DialogDescription>
              Are you sure you want to delete this lesson? This action cannot be undone.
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
