import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router'

import {
  ArrowRightLeft,
  CalendarClock,
  ChevronRight,
  Loader2,
  Pencil,
  Plus,
  RefreshCw,
  Trash2,
} from 'lucide-react'
import { toast } from 'sonner'

import {
  timetableApi,
  type DayOfWeek,
  type ScheduleDayResponse,
  type TemplateType,
  type TimetableTaskResponse,
  type TimetableTemplateResponse,
  type TodayScheduleResponse,
  type WeekScheduleResponse,
} from '@/api/timetable.api'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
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
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Separator } from '@/components/ui/separator'
import { Switch } from '@/components/ui/switch'
import { Textarea } from '@/components/ui/textarea'
import { useDataStore } from '@/stores/dataStore'

const DAY_ORDER: DayOfWeek[] = [
  'Monday',
  'Tuesday',
  'Wednesday',
  'Thursday',
  'Friday',
  'Saturday',
  'Sunday',
]

const TEMPLATE_TYPE_LABELS: Record<TemplateType, string> = {
  weekday: 'Weekday',
  weekend: 'Weekend',
  custom: 'Custom',
}

const PRIORITY_OPTIONS = ['low', 'medium', 'high', 'critical'] as const
const TEMPLATE_TYPE_OPTIONS: TemplateType[] = ['weekday', 'weekend', 'custom']

interface TemplateFormState {
  name: string
  template_type: TemplateType
}

interface TaskFormState {
  template_id: string
  custom_schedule_id: string
  title: string
  emoji: string
  category_id: string
  description: string
  start_time: string
  end_time: string
  priority: string
  color: string
  is_active: boolean
}

function emptyTemplateForm(): TemplateFormState {
  return {
    name: '',
    template_type: 'custom',
  }
}

function emptyTaskForm(): TaskFormState {
  return {
    template_id: '',
    custom_schedule_id: '',
    title: '',
    emoji: '🕒',
    category_id: '',
    description: '',
    start_time: '08:00',
    end_time: '09:00',
    priority: 'medium',
    color: '#4FD1C5',
    is_active: true,
  }
}

function getDayScope(day: ScheduleDayResponse | TodayScheduleResponse | null) {
  if (!day) {
    return { template_id: '', custom_schedule_id: '' }
  }

  if (day.is_custom && day.custom_schedule_id) {
    return { template_id: '', custom_schedule_id: day.custom_schedule_id }
  }

  return { template_id: day.template_id, custom_schedule_id: '' }
}

function taskScopeLabel(task: TimetableTaskResponse) {
  if (task.custom_schedule_id) return 'Custom'
  if (task.template_id) return 'Template'
  return 'Unscoped'
}

function taskTimeRange(task: TimetableTaskResponse) {
  return `${task.start_time} - ${task.end_time}`
}

function priorityVariant(priority: string): 'default' | 'secondary' | 'destructive' | 'outline' | 'signal' | 'warn' {
  if (priority === 'critical') return 'destructive'
  if (priority === 'high') return 'warn'
  if (priority === 'medium') return 'signal'
  return 'secondary'
}

export default function Timetable() {
  const categories = useDataStore((state) => state.categories)
  const categoryById = useMemo(() => {
    return new Map(categories.map((category) => [category.id, category]))
  }, [categories])

  const [today, setToday] = useState<TodayScheduleResponse | null>(null)
  const [week, setWeek] = useState<WeekScheduleResponse | null>(null)
  const [templates, setTemplates] = useState<TimetableTemplateResponse[]>([])
  const [selectedDay, setSelectedDay] = useState<DayOfWeek>('Monday')
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const [templateDialogOpen, setTemplateDialogOpen] = useState(false)
  const [editingTemplate, setEditingTemplate] = useState<TimetableTemplateResponse | null>(null)
  const [templateForm, setTemplateForm] = useState<TemplateFormState>(emptyTemplateForm())

  const [taskDialogOpen, setTaskDialogOpen] = useState(false)
  const [editingTask, setEditingTask] = useState<TimetableTaskResponse | null>(null)
  const [taskForm, setTaskForm] = useState<TaskFormState>(emptyTaskForm())

  const [deleteTemplateTarget, setDeleteTemplateTarget] = useState<TimetableTemplateResponse | null>(null)
  const [deleteTaskTarget, setDeleteTaskTarget] = useState<TimetableTaskResponse | null>(null)

  const loadTimetable = async (showSpinner = true) => {
    if (showSpinner) setLoading(true)
    else setRefreshing(true)

    try {
      const [todayData, weekData, templatesData] = await Promise.all([
        timetableApi.getToday(),
        timetableApi.getWeek(),
        timetableApi.listTemplates(),
      ])

      setToday(todayData)
      setWeek(weekData)
      setTemplates(templatesData)
      setSelectedDay((current) => {
        const availableDays = weekData.days.map((day) => day.day_of_week)
        if (availableDays.includes(current)) return current
        return todayData.day_of_week
      })
      setError(null)
    } catch (loadError) {
      const message = loadError instanceof Error ? loadError.message : 'Failed to load timetable'
      setError(message)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => {
    void loadTimetable(true)
  }, [])

  const activeDay = useMemo(() => {
    const weekDay = week?.days.find((day) => day.day_of_week === selectedDay)
    return weekDay ?? today
  }, [selectedDay, today, week])

  const currentTask = activeDay?.day_of_week === today?.day_of_week ? today?.current_task ?? null : null
  const nextTask = activeDay?.day_of_week === today?.day_of_week ? today?.next_task ?? null : null

  const openCreateTemplate = () => {
    setEditingTemplate(null)
    setTemplateForm(emptyTemplateForm())
    setTemplateDialogOpen(true)
  }

  const openEditTemplate = (template: TimetableTemplateResponse) => {
    setEditingTemplate(template)
    setTemplateForm({
      name: template.name,
      template_type: template.template_type,
    })
    setTemplateDialogOpen(true)
  }

  const openCreateTask = () => {
    if (!activeDay) return
    setEditingTask(null)
    setTaskForm({
      ...emptyTaskForm(),
      ...getDayScope(activeDay),
    })
    setTaskDialogOpen(true)
  }

  const openEditTask = (task: TimetableTaskResponse) => {
    setEditingTask(task)
    setTaskForm({
      template_id: task.template_id ?? '',
      custom_schedule_id: task.custom_schedule_id ?? '',
      title: task.title,
      emoji: task.emoji,
      category_id: task.category_id ?? '',
      description: task.description,
      start_time: task.start_time,
      end_time: task.end_time,
      priority: task.priority,
      color: task.color,
      is_active: task.is_active,
    })
    setTaskDialogOpen(true)
  }

  const submitTemplate = async () => {
    const payload = {
      name: templateForm.name.trim(),
      template_type: templateForm.template_type,
    }

    if (!payload.name) {
      toast.error('Template name is required')
      return
    }

    try {
      if (editingTemplate) {
        await timetableApi.updateTemplate(editingTemplate.id, payload)
        toast.success('Template updated')
      } else {
        await timetableApi.createTemplate(payload)
        toast.success('Template created')
      }
      setTemplateDialogOpen(false)
      setEditingTemplate(null)
      await loadTimetable(false)
    } catch (submitError) {
      const message = submitError instanceof Error ? submitError.message : 'Failed to save template'
      toast.error(message)
    }
  }

  const submitTask = async () => {
    const scope = editingTask
      ? {
          template_id: editingTask.template_id,
          custom_schedule_id: editingTask.custom_schedule_id,
        }
      : getDayScope(activeDay)

    if (!taskForm.title.trim()) {
      toast.error('Task title is required')
      return
    }

    const payload = {
      ...scope,
      title: taskForm.title.trim(),
      emoji: taskForm.emoji.trim() || '🕒',
      category_id: taskForm.category_id || null,
      description: taskForm.description.trim(),
      start_time: taskForm.start_time,
      end_time: taskForm.end_time,
      priority: taskForm.priority,
      color: taskForm.color,
      is_active: taskForm.is_active,
    }

    try {
      if (editingTask) {
        await timetableApi.updateTask(editingTask.id, payload)
        toast.success('Task updated')
      } else {
        await timetableApi.createTask(payload)
        toast.success('Task created')
      }
      setTaskDialogOpen(false)
      setEditingTask(null)
      await loadTimetable(false)
    } catch (submitError) {
      const message = submitError instanceof Error ? submitError.message : 'Failed to save task'
      toast.error(message)
    }
  }

  const removeTemplate = async () => {
    if (!deleteTemplateTarget) return

    try {
      await timetableApi.deleteTemplate(deleteTemplateTarget.id)
      toast.success('Template deleted')
      setDeleteTemplateTarget(null)
      await loadTimetable(false)
    } catch (deleteError) {
      const message = deleteError instanceof Error ? deleteError.message : 'Failed to delete template'
      toast.error(message)
    }
  }

  const removeTask = async () => {
    if (!deleteTaskTarget) return

    try {
      await timetableApi.deleteTask(deleteTaskTarget.id)
      toast.success('Task deleted')
      setDeleteTaskTarget(null)
      await loadTimetable(false)
    } catch (deleteError) {
      const message = deleteError instanceof Error ? deleteError.message : 'Failed to delete task'
      toast.error(message)
    }
  }

  const detachActiveDay = async () => {
    if (!activeDay) return
    try {
      await timetableApi.detachDay(activeDay.day_of_week)
      toast.success(`${activeDay.day_of_week} detached`)
      await loadTimetable(false)
    } catch (detachError) {
      const message = detachError instanceof Error ? detachError.message : 'Failed to detach day'
      toast.error(message)
    }
  }

  const reattachActiveDay = async () => {
    if (!activeDay) return
    try {
      await timetableApi.reattachDay(activeDay.day_of_week)
      toast.success(`${activeDay.day_of_week} reattached`)
      await loadTimetable(false)
    } catch (reattachError) {
      const message = reattachError instanceof Error ? reattachError.message : 'Failed to reattach day'
      toast.error(message)
    }
  }

  const selectedTasks = activeDay?.tasks ?? []

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div className="space-y-2">
          <div className="flex items-center gap-2 text-text-secondary text-sm">
            <CalendarClock size={16} />
            <span>Phase 2</span>
          </div>
          <h1 className="text-2xl font-display font-semibold text-text-primary">
            Timetable
          </h1>
          <p className="text-sm text-text-secondary max-w-2xl">
            Weekly routines, template inheritance, and task editing backed by the FastAPI timetable APIs.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button variant="outline" onClick={() => loadTimetable(false)} disabled={refreshing}>
            {refreshing ? <Loader2 size={14} className="animate-spin" /> : <RefreshCw size={14} />}
            Refresh
          </Button>
          <Button onClick={openCreateTemplate}>
            <Plus size={14} />
            New Template
          </Button>
        </div>
      </div>

      {error && (
        <Card className="border-accent-critical/40">
          <CardContent className="p-4 text-sm text-accent-critical">
            {error}
          </CardContent>
        </Card>
      )}

      {loading ? (
        <div className="grid gap-4 lg:grid-cols-2">
          <Card className="animate-pulse">
            <CardContent className="p-6 h-64" />
          </Card>
          <Card className="animate-pulse">
            <CardContent className="p-6 h-64" />
          </Card>
        </div>
      ) : (
        <>
          <div className="grid gap-4 lg:grid-cols-3">
            <Card className="lg:col-span-2">
              <CardContent className="p-5 space-y-4">
                <div className="flex items-center justify-between gap-4">
                  <div>
                    <h2 className="font-display font-semibold text-text-primary">
                      Today
                    </h2>
                    <p className="text-sm text-text-secondary">
                      {today?.day_of_week ?? 'Loading'}
                    </p>
                  </div>
                  <Badge variant={today?.is_custom ? 'warn' : 'signal'}>
                    {today?.is_custom ? 'Custom' : 'Linked'}
                  </Badge>
                </div>

                <Separator className="bg-border-hairline" />

                <div className="grid gap-4 md:grid-cols-2">
                  <div className="space-y-2">
                    <p className="text-xs uppercase tracking-wider text-text-muted">
                      Current Task
                    </p>
                    {currentTask ? (
                      <div className="rounded-lg border border-border-hairline bg-bg-panel-raised p-4">
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <h3 className="font-semibold text-text-primary">
                              {currentTask.emoji} {currentTask.title}
                            </h3>
                            <p className="text-xs text-text-secondary mt-1">
                              {taskTimeRange(currentTask)}
                            </p>
                          </div>
                          <Badge variant={priorityVariant(currentTask.priority)}>
                            {currentTask.priority}
                          </Badge>
                        </div>
                        <p className="mt-3 text-sm text-text-secondary">
                          {currentTask.description || 'No description provided.'}
                        </p>
                      </div>
                    ) : (
                      <p className="text-sm text-text-secondary">
                        No active task at the moment.
                      </p>
                    )}
                  </div>

                  <div className="space-y-2">
                    <p className="text-xs uppercase tracking-wider text-text-muted">
                      Next Task
                    </p>
                    {nextTask ? (
                      <div className="rounded-lg border border-border-hairline bg-bg-panel-raised p-4">
                        <h3 className="font-semibold text-text-primary">
                          {nextTask.emoji} {nextTask.title}
                        </h3>
                        <p className="text-xs text-text-secondary mt-1">
                          {taskTimeRange(nextTask)}
                        </p>
                      </div>
                    ) : (
                      <p className="text-sm text-text-secondary">
                        No upcoming task found.
                      </p>
                    )}
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <Button
                    variant={today?.is_custom ? 'outline' : 'default'}
                    onClick={today?.is_custom ? reattachActiveDay : detachActiveDay}
                    disabled={!activeDay}
                  >
                    <ArrowRightLeft size={14} />
                    {today?.is_custom ? 'Reattach Day' : 'Detach Day'}
                  </Button>
                  <Button onClick={openCreateTask} disabled={!activeDay}>
                    <Plus size={14} />
                    Add Task
                  </Button>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="p-5 space-y-3">
                <div className="flex items-center justify-between">
                  <h2 className="font-display font-semibold text-text-primary">
                    Week View
                  </h2>
                  <Badge variant="secondary">{week?.days.length ?? 0} days</Badge>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  {DAY_ORDER.map((day) => {
                    const dayData = week?.days.find((item) => item.day_of_week === day)
                    const active = selectedDay === day

                    return (
                      <button
                        key={day}
                        type="button"
                        onClick={() => setSelectedDay(day)}
                        className={[
                          'rounded-lg border p-3 text-left transition-colors',
                          active
                            ? 'border-accent-signal bg-accent-signal/10'
                            : 'border-border-hairline bg-bg-panel-raised hover:border-accent-signal/30',
                        ].join(' ')}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="text-sm font-medium text-text-primary">
                            {day.slice(0, 3)}
                          </span>
                          <Badge variant={dayData?.is_custom ? 'warn' : 'secondary'} className="text-[10px]">
                            {dayData?.is_custom ? 'Custom' : 'Linked'}
                          </Badge>
                        </div>
                        <p className="mt-2 text-xs text-text-secondary truncate">
                          {dayData?.template.name ?? 'No template'}
                        </p>
                      </button>
                    )
                  })}
                </div>
              </CardContent>
            </Card>
          </div>

          <div className="grid gap-4 lg:grid-cols-[1.5fr_1fr]">
            <Card>
              <CardContent className="p-5 space-y-4">
                <div className="flex items-center justify-between gap-4">
                  <div>
                    <h2 className="font-display font-semibold text-text-primary">
                      {activeDay?.day_of_week ?? 'Selected Day'}
                    </h2>
                    <p className="text-sm text-text-secondary">
                      {activeDay?.is_custom
                        ? activeDay.custom_schedule?.name ?? 'Custom schedule'
                        : activeDay?.template.name ?? 'Linked template'}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant={activeDay?.is_custom ? 'warn' : 'signal'}>
                      {activeDay?.is_custom ? 'Custom' : 'Linked'}
                    </Badge>
                    <Button size="sm" onClick={openCreateTask} disabled={!activeDay}>
                      <Plus size={14} />
                      Task
                    </Button>
                  </div>
                </div>

                <Separator className="bg-border-hairline" />

                <div className="space-y-2">
                  {selectedTasks.length === 0 ? (
                    <p className="text-sm text-text-secondary">
                      No tasks defined for this day.
                    </p>
                  ) : (
                    selectedTasks.map((task) => {
                      const category = task.category_id ? categoryById.get(task.category_id) : null

                      return (
                        <div
                          key={task.id}
                          className="flex flex-col gap-3 rounded-lg border border-border-hairline bg-bg-panel-raised p-4 md:flex-row md:items-center md:justify-between"
                        >
                          <div className="min-w-0">
                            <div className="flex items-center gap-2">
                              <span className="text-lg">{task.emoji || '🕒'}</span>
                              <h3 className="font-medium text-text-primary truncate">
                                {task.title}
                              </h3>
                            </div>
                            <p className="mt-1 text-xs text-text-secondary">
                              {taskTimeRange(task)} · {taskScopeLabel(task)}
                              {category ? ` · ${category.icon} ${category.name}` : ''}
                            </p>
                          </div>

                          <div className="flex items-center gap-2">
                            <Badge variant={priorityVariant(task.priority)}>
                              {task.priority}
                            </Badge>
                            <Badge variant="secondary">
                              {task.is_active ? 'Active' : 'Paused'}
                            </Badge>
                            <Button size="icon" variant="ghost" onClick={() => openEditTask(task)}>
                              <Pencil size={14} />
                            </Button>
                            <Button
                              size="icon"
                              variant="ghost"
                              className="text-accent-critical hover:text-accent-critical"
                              onClick={() => setDeleteTaskTarget(task)}
                            >
                              <Trash2 size={14} />
                            </Button>
                          </div>
                        </div>
                      )
                    })
                  )}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="p-5 space-y-4">
                <div className="flex items-center justify-between">
                  <h2 className="font-display font-semibold text-text-primary">
                    Templates
                  </h2>
                  <Badge variant="secondary">{templates.length}</Badge>
                </div>

                <div className="space-y-3">
                  {templates.map((template) => (
                    <div
                      key={template.id}
                      className="rounded-lg border border-border-hairline bg-bg-panel-raised p-4 space-y-3"
                    >
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <h3 className="font-medium text-text-primary">
                            {template.name}
                          </h3>
                          <p className="text-xs text-text-secondary mt-1">
                            {TEMPLATE_TYPE_LABELS[template.template_type]} template
                          </p>
                        </div>
                        <div className="flex items-center gap-2">
                          {template.is_default && <Badge variant="signal">Default</Badge>}
                          <Button size="icon" variant="ghost" onClick={() => openEditTemplate(template)}>
                            <Pencil size={14} />
                          </Button>
                          {!template.is_default && (
                            <Button
                              size="icon"
                              variant="ghost"
                              className="text-accent-critical hover:text-accent-critical"
                              onClick={() => setDeleteTemplateTarget(template)}
                            >
                              <Trash2 size={14} />
                            </Button>
                          )}
                        </div>
                      </div>

                      <div className="flex flex-wrap items-center gap-2">
                        <Badge variant="secondary">{template.tasks.length} tasks</Badge>
                        <Badge variant="secondary">
                          {template.template_type}
                        </Badge>
                      </div>

                      {template.tasks.length > 0 && (
                        <div className="space-y-2">
                          {template.tasks.slice(0, 3).map((task) => (
                            <div
                              key={task.id}
                              className="flex items-center justify-between gap-2 text-xs text-text-secondary"
                            >
                              <span className="truncate">
                                {task.emoji || '🕒'} {task.title}
                              </span>
                              <span className="shrink-0">
                                {task.start_time} - {task.end_time}
                              </span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </>
      )}

      <Dialog open={templateDialogOpen} onOpenChange={setTemplateDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              {editingTemplate ? 'Edit Template' : 'New Template'}
            </DialogTitle>
            <DialogDescription>
              Keep timetable templates reusable so linked days update together.
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label>Name</Label>
              <Input
                value={templateForm.name}
                onChange={(e) =>
                  setTemplateForm((current) => ({ ...current, name: e.target.value }))
                }
                placeholder="Weekday Template"
              />
            </div>

            <div className="space-y-2">
              <Label>Type</Label>
              <Select
                value={templateForm.template_type}
                onValueChange={(value) =>
                  setTemplateForm((current) => ({
                    ...current,
                    template_type: value as TemplateType,
                  }))
                }
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {TEMPLATE_TYPE_OPTIONS.map((type) => (
                    <SelectItem key={type} value={type}>
                      {TEMPLATE_TYPE_LABELS[type]}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          <DialogFooter>
            <Button variant="ghost" onClick={() => setTemplateDialogOpen(false)}>
              Cancel
            </Button>
            <Button onClick={submitTemplate}>
              {editingTemplate ? 'Save Changes' : 'Create Template'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={taskDialogOpen} onOpenChange={setTaskDialogOpen}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>
              {editingTask ? 'Edit Task' : 'New Task'}
            </DialogTitle>
            <DialogDescription>
              {activeDay?.is_custom
                ? 'This task will live inside the detached custom schedule.'
                : 'This task will inherit from the linked template.'}
            </DialogDescription>
          </DialogHeader>

          <div className="grid gap-4 py-4 md:grid-cols-2">
            <div className="space-y-2 md:col-span-2">
              <Label>Title</Label>
              <Input
                value={taskForm.title}
                onChange={(e) =>
                  setTaskForm((current) => ({ ...current, title: e.target.value }))
                }
                placeholder="Focus Block"
              />
            </div>

            <div className="space-y-2">
              <Label>Emoji</Label>
              <Input
                value={taskForm.emoji}
                onChange={(e) =>
                  setTaskForm((current) => ({ ...current, emoji: e.target.value }))
                }
                placeholder="🧠"
              />
            </div>

            <div className="space-y-2">
              <Label>Category</Label>
              <Select
                value={taskForm.category_id || 'none'}
                onValueChange={(value) =>
                  setTaskForm((current) => ({
                    ...current,
                    category_id: value === 'none' ? '' : value,
                  }))
                }
              >
                <SelectTrigger>
                  <SelectValue placeholder="Optional" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="none">None</SelectItem>
                  {categories.map((category) => (
                    <SelectItem key={category.id} value={category.id}>
                      {category.icon} {category.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2 md:col-span-2">
              <Label>Description</Label>
              <Textarea
                value={taskForm.description}
                onChange={(e) =>
                  setTaskForm((current) => ({ ...current, description: e.target.value }))
                }
                placeholder="Optional notes for this task"
              />
            </div>

            <div className="space-y-2">
              <Label>Start</Label>
              <Input
                type="time"
                value={taskForm.start_time}
                onChange={(e) =>
                  setTaskForm((current) => ({ ...current, start_time: e.target.value }))
                }
              />
            </div>

            <div className="space-y-2">
              <Label>End</Label>
              <Input
                type="time"
                value={taskForm.end_time}
                onChange={(e) =>
                  setTaskForm((current) => ({ ...current, end_time: e.target.value }))
                }
              />
            </div>

            <div className="space-y-2">
              <Label>Priority</Label>
              <Select
                value={taskForm.priority}
                onValueChange={(value) =>
                  setTaskForm((current) => ({ ...current, priority: value }))
                }
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {PRIORITY_OPTIONS.map((priority) => (
                    <SelectItem key={priority} value={priority}>
                      {priority}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>Color</Label>
              <Input
                type="color"
                value={taskForm.color}
                onChange={(e) =>
                  setTaskForm((current) => ({ ...current, color: e.target.value }))
                }
                className="h-10 p-1"
              />
            </div>

            <div className="flex items-center justify-between rounded-lg border border-border-hairline bg-bg-panel-raised px-4 py-3 md:col-span-2">
              <div>
                <p className="text-sm font-medium text-text-primary">
                  Active
                </p>
                <p className="text-xs text-text-secondary">
                  Disabled tasks remain stored but do not appear in the active schedule.
                </p>
              </div>
              <Switch
                checked={taskForm.is_active}
                onCheckedChange={(checked) =>
                  setTaskForm((current) => ({ ...current, is_active: checked }))
                }
              />
            </div>
          </div>

          <DialogFooter>
            <Button variant="ghost" onClick={() => setTaskDialogOpen(false)}>
              Cancel
            </Button>
            <Button onClick={submitTask}>
              {editingTask ? 'Save Changes' : 'Create Task'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={Boolean(deleteTemplateTarget)} onOpenChange={(open) => !open && setDeleteTemplateTarget(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Template?</DialogTitle>
            <DialogDescription>
              This removes the template and returns linked days back to their default layout.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setDeleteTemplateTarget(null)}>
              Cancel
            </Button>
            <Button variant="destructive" onClick={removeTemplate}>
              Delete Template
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={Boolean(deleteTaskTarget)} onOpenChange={(open) => !open && setDeleteTaskTarget(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Task?</DialogTitle>
            <DialogDescription>
              This removes the task from the timetable permanently.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setDeleteTaskTarget(null)}>
              Cancel
            </Button>
            <Button variant="destructive" onClick={removeTask}>
              Delete Task
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <div className="flex items-center justify-between gap-2 text-xs text-text-muted">
        <span>
          Integrated with FastAPI timetable endpoints
        </span>
        <Link to="/" className="inline-flex items-center gap-1 hover:text-text-primary transition-colors">
          Back to Dashboard
          <ChevronRight size={12} />
        </Link>
      </div>
    </div>
  )
}
