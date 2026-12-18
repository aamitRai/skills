import { jsonFetch } from './client'

export interface GoalCardResponse {
  id: string
  user_id: string
  title: string
  goal_items: string[]
  sort_order: number
  created_at: string
  updated_at: string
}

export interface GoalCardCreatePayload {
  title: string
  goal_items: string[]
  sort_order?: number
}

export interface GoalCardUpdatePayload {
  title?: string
  goal_items?: string[]
  sort_order?: number
}

export const goalsApi = {
  async getAll(): Promise<GoalCardResponse[]> {
    return jsonFetch<GoalCardResponse[]>('/api/goals/')
  },

  async getById(goalId: string): Promise<GoalCardResponse> {
    return jsonFetch<GoalCardResponse>(`/api/goals/${goalId}`)
  },

  async create(payload: GoalCardCreatePayload): Promise<GoalCardResponse> {
    return jsonFetch<GoalCardResponse>('/api/goals/', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  async update(
    goalId: string,
    payload: GoalCardUpdatePayload,
  ): Promise<GoalCardResponse> {
    return jsonFetch<GoalCardResponse>(`/api/goals/${goalId}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    })
  },

  async delete(goalId: string): Promise<void> {
    await jsonFetch<void>(`/api/goals/${goalId}`, {
      method: 'DELETE',
    })
  },
}
