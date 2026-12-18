import { jsonFetch } from './client'

export interface LifeRuleResponse {
  id: string
  user_id: string
  title: string
  description: string
  category: string
  sort_order: number
  created_at: string
  updated_at: string
}

export interface LifeRuleCreatePayload {
  title: string
  description: string
  category?: string | null
  sort_order?: number
}

export interface LifeRuleUpdatePayload {
  title?: string
  description?: string
  category?: string | null
  sort_order?: number
}

export const lifeRulesApi = {
  async getAll(): Promise<LifeRuleResponse[]> {
    return jsonFetch<LifeRuleResponse[]>('/api/life-rules/')
  },

  async getById(ruleId: string): Promise<LifeRuleResponse> {
    return jsonFetch<LifeRuleResponse>(`/api/life-rules/${ruleId}`)
  },

  async create(payload: LifeRuleCreatePayload): Promise<LifeRuleResponse> {
    return jsonFetch<LifeRuleResponse>('/api/life-rules/', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  async update(
    ruleId: string,
    payload: LifeRuleUpdatePayload,
  ): Promise<LifeRuleResponse> {
    return jsonFetch<LifeRuleResponse>(`/api/life-rules/${ruleId}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    })
  },

  async delete(ruleId: string): Promise<void> {
    await jsonFetch<void>(`/api/life-rules/${ruleId}`, {
      method: 'DELETE',
    })
  },
}
