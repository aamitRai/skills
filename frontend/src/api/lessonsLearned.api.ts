import { jsonFetch } from './client'

export interface LessonLearnedResponse {
  id: string
  user_id: string
  title: string
  experience: string
  lesson: string
  category: string
  experienced_at: string | null
  created_at: string
  updated_at: string
}

export interface LessonLearnedCreatePayload {
  title: string
  experience: string
  lesson: string
  category?: string | null
  experienced_at?: string | null
}

export interface LessonLearnedUpdatePayload {
  title?: string
  experience?: string
  lesson?: string
  category?: string | null
  experienced_at?: string | null
}

export const lessonsLearnedApi = {
  async getAll(): Promise<LessonLearnedResponse[]> {
    return jsonFetch<LessonLearnedResponse[]>('/api/lessons-learned/')
  },

  async getById(lessonId: string): Promise<LessonLearnedResponse> {
    return jsonFetch<LessonLearnedResponse>(`/api/lessons-learned/${lessonId}`)
  },

  async create(payload: LessonLearnedCreatePayload): Promise<LessonLearnedResponse> {
    return jsonFetch<LessonLearnedResponse>('/api/lessons-learned/', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  async update(
    lessonId: string,
    payload: LessonLearnedUpdatePayload,
  ): Promise<LessonLearnedResponse> {
    return jsonFetch<LessonLearnedResponse>(`/api/lessons-learned/${lessonId}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    })
  },

  async delete(lessonId: string): Promise<void> {
    await jsonFetch<void>(`/api/lessons-learned/${lessonId}`, {
      method: 'DELETE',
    })
  },
}
