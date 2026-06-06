/**
 * Pinia Store
 */

import { defineStore } from 'pinia'
import { analyticsApi, knowledgeApi, attractionApi } from '@/api'

// 用户Store
export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('admin_token') || '',
    userInfo: null
  }),

  getters: {
    isLoggedIn: (state) => !!state.token
  },

  actions: {
    setToken(token) {
      this.token = token
      localStorage.setItem('admin_token', token)
    },

    logout() {
      this.token = ''
      this.userInfo = null
      localStorage.removeItem('admin_token')
    }
  }
})

// 数据Store
export const useDataStore = defineStore('data', {
  state: () => ({
    dashboard: null,
    loading: false
  }),

  actions: {
    async fetchDashboard() {
      this.loading = true
      try {
        const data = await analyticsApi.getDashboard()
        this.dashboard = data
        return data
      } catch (err) {
        console.error('获取数据大屏失败:', err)
        throw err
      } finally {
        this.loading = false
      }
    }
  }
})

// 知识库Store
export const useKnowledgeStore = defineStore('knowledge', {
  state: () => ({
    documents: [],
    qaPairs: [],
    graph: null,
    loading: false
  }),

  actions: {
    async fetchDocuments(params) {
      this.loading = true
      try {
        const data = await knowledgeApi.listDocuments(params)
        this.documents = data.documents
        return data
      } catch (err) {
        console.error('获取文档列表失败:', err)
        throw err
      } finally {
        this.loading = false
      }
    },

    async fetchQAPairs(params) {
      this.loading = true
      try {
        const data = await knowledgeApi.listQAPairs(params)
        this.qaPairs = data.qa_pairs
        return data
      } catch (err) {
        console.error('获取问答对失败:', err)
        throw err
      } finally {
        this.loading = false
      }
    },

    async fetchGraph() {
      this.loading = true
      try {
        const data = await knowledgeApi.getGraph()
        this.graph = data
        return data
      } catch (err) {
        console.error('获取知识图谱失败:', err)
        throw err
      } finally {
        this.loading = false
      }
    }
  }
})

// 景点Store
export const useAttractionStore = defineStore('attraction', {
  state: () => ({
    attractions: [],
    categories: [],
    loading: false
  }),

  actions: {
    async fetchAttractions(params) {
      this.loading = true
      try {
        const data = await attractionApi.list(params)
        this.attractions = data.attractions
        return data
      } catch (err) {
        console.error('获取景点列表失败:', err)
        throw err
      } finally {
        this.loading = false
      }
    },

    async fetchCategories() {
      try {
        const data = await attractionApi.getCategories()
        this.categories = data.categories
        return data
      } catch (err) {
        console.error('获取分类失败:', err)
        throw err
      }
    }
  }
})
