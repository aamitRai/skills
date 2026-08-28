import { jsonFetch } from './client'

export type DayOfWeek =
  | 'Monday'
  | 'Tuesday'
  | 'Wednesday'
  | 'Thursday'
  | 'Friday'
  | 'Saturday'
  | 'Sunday'

export type TemplateType = 'weekday' | 'weekend' | 'custom'

export interface TimetableTaskResponse {
  id: string
  user_id: string
  template_id: string | null
  custom_schedule_id: string | null
  title: string
  emoji: string
  category_id: string | null
  description: string
  start_time: string
  end_time: string
  duration_minutes: number | null
  priority: string
  color: string
  sort_order: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface TimetableTemplateSummary {
  id: string
  name: string
  template_type: TemplateType
  is_default: boolean
}

export interface CustomScheduleSummary {
  id: string
  day_of_week: DayOfWeek
  name: string
  source_template_id: string | null
}

export interface ScheduleDayResponse {
  id: string
  user_id: string
  day_of_week: DayOfWeek
  template_id: string
  default_template_id: string
  is_custom: boolean
  custom_schedule_id: string | null
  template: TimetableTemplateSummary
  custom_schedule: CustomScheduleSummary | null
  tasks: TimetableTaskResponse[]
  created_at: string
  updated_at: string
}

export interface TodayScheduleResponse extends ScheduleDayResponse {
  current_time: string
  current_task: TimetableTaskResponse | null
  next_task: TimetableTaskResponse | null
}

export interface WeekScheduleResponse {
  days: ScheduleDayResponse[]
}

export interface TimetableTemplateResponse {
  id: string
  user_id: string
  name: string
  template_type: TemplateType
  is_default: boolean
  tasks: TimetableTaskResponse[]
  created_at: string
  updated_at: string
}

export interface TimetableTemplateCreatePayload {
  name: string
  template_type?: TemplateType
  is_default?: boolean
}

export interface TimetableTemplateUpdatePayload {
  name?: string
  template_type?: TemplateType
  is_default?: boolean
}

export interface TimetableTaskCreatePayload {
  template_id?: string | null
  custom_schedule_id?: string | null
  title: string
  emoji?: string
  category_id?: string | null
  description?: string
  start_time: string
  end_time: string
  priority?: string
  color?: string
  is_active?: boolean
}

export interface TimetableTaskUpdatePayload {
  template_id?: string | null
  custom_schedule_id?: string | null
  title?: string
  emoji?: string
  category_id?: string | null
  description?: string
  start_time?: string
  end_time?: string
  priority?: string
  color?: string
  is_active?: boolean
}

export const timetableApi = {
  async getToday(): Promise<TodayScheduleResponse> {
    return jsonFetch<TodayScheduleResponse>('/api/timetable/today')
  },

  async getWeek(): Promise<WeekScheduleResponse> {
    return jsonFetch<WeekScheduleResponse>('/api/timetable/week')
  },

  async listTemplates(): Promise<TimetableTemplateResponse[]> {
    return jsonFetch<TimetableTemplateResponse[]>('/api/templates')
  },

  async getTemplate(templateId: string): Promise<TimetableTemplateResponse> {
    return jsonFetch<TimetableTemplateResponse>(`/api/templates/${templateId}`)
  },

  async createTemplate(
    payload: TimetableTemplateCreatePayload,
  ): Promise<TimetableTemplateResponse> {
    return jsonFetch<TimetableTemplateResponse>('/api/templates', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  async updateTemplate(
    templateId: string,
    payload: TimetableTemplateUpdatePayload,
  ): Promise<TimetableTemplateResponse> {
    return jsonFetch<TimetableTemplateResponse>(`/api/templates/${templateId}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    })
  },

  async deleteTemplate(templateId: string): Promise<void> {
    await jsonFetch<void>(`/api/templates/${templateId}`, {
      method: 'DELETE',
    })
  },

  async createTask(
    payload: TimetableTaskCreatePayload,
  ): Promise<TimetableTaskResponse> {
    return jsonFetch<TimetableTaskResponse>('/api/tasks', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  async updateTask(
    taskId: string,
    payload: TimetableTaskUpdatePayload,
  ): Promise<TimetableTaskResponse> {
    return jsonFetch<TimetableTaskResponse>(`/api/tasks/${taskId}`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    })
  },

  async deleteTask(taskId: string): Promise<void> {
    await jsonFetch<void>(`/api/tasks/${taskId}`, {
      method: 'DELETE',
    })
  },

  async detachDay(dayOfWeek: DayOfWeek): Promise<ScheduleDayResponse> {
    return jsonFetch<ScheduleDayResponse>(`/api/days/${dayOfWeek}/detach`, {
      method: 'POST',
    })
  },

  async reattachDay(dayOfWeek: DayOfWeek): Promise<ScheduleDayResponse> {
    return jsonFetch<ScheduleDayResponse>(`/api/days/${dayOfWeek}/reattach`, {
      method: 'POST',
    })
  },
}
