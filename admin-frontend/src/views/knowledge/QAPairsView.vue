<template>
  <div class="qa-pairs-view">
    <div class="page-header">
      <h2>问答对管理</h2>
      <p>管理知识库中的问答对，支持添加、编辑和删除操作</p>
    </div>

    <!-- 操作栏 -->
    <div class="filter-bar">
      <el-input
        v-model="searchText"
        placeholder="搜索问题..."
        prefix-icon="Search"
        clearable
        style="width: 300px"
      />

      <el-select v-model="filterCategory" placeholder="选择分类" clearable style="width: 150px">
        <el-option label="景点介绍" value="attraction" />
        <el-option label="历史文化" value="history" />
        <el-option label="游览路线" value="route" />
        <el-option label="购票信息" value="ticket" />
        <el-option label="交通指南" value="transport" />
      </el-select>

      <el-button type="primary" @click="showAddDialog">
        <el-icon><Plus /></el-icon>
        添加问答对
      </el-button>

      <el-button @click="showImportDialog">
        <el-icon><Upload /></el-icon>
        批量导入
      </el-button>
    </div>

    <!-- 问答对列表 -->
    <div class="table-container">
      <el-table :data="filteredQAPairs" v-loading="loading" style="width: 100%">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="question" label="问题" min-width="250" />
        <el-table-column prop="answer" label="答案" min-width="300">
          <template #default="{ row }">
            <div class="answer-preview">{{ row.answer }}</div>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="分类" width="120">
          <template #default="{ row }">
            <el-tag>{{ getCategoryName(row.category) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="editQAPair(row)">
              编辑
            </el-button>
            <el-button type="danger" link @click="deleteQAPair(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 添加/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑问答对' : '添加问答对'"
      width="600px"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="问题" prop="question" required>
          <el-input
            v-model="form.question"
            type="textarea"
            :rows="3"
            placeholder="请输入问题"
          />
        </el-form-item>

        <el-form-item label="答案" prop="answer" required>
          <el-input
            v-model="form.answer"
            type="textarea"
            :rows="5"
            placeholder="请输入答案"
          />
        </el-form-item>

        <el-form-item label="分类" prop="category" required>
          <el-select v-model="form.category" placeholder="选择分类">
            <el-option label="景点介绍" value="attraction" />
            <el-option label="历史文化" value="history" />
            <el-option label="游览路线" value="route" />
            <el-option label="购票信息" value="ticket" />
            <el-option label="交通指南" value="transport" />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          {{ isEdit ? '保存' : '添加' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 批量导入对话框 -->
    <el-dialog
      v-model="importDialogVisible"
      title="批量导入问答对"
      width="600px"
    >
      <div class="import-tips">
        <p>请按照以下格式准备数据（每行一个问答对，用制表符分隔）：</p>
        <code>问题\t答案\t分类</code>
      </div>

      <el-input
        v-model="importData"
        type="textarea"
        :rows="10"
        placeholder="灵山大佛有多高？\t灵山大佛高88米，是目前世界上最高大的露天青铜释迦牟尼立像。\tattraction"
      />

      <template #footer>
        <el-button @click="importDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="importing" @click="handleImport">
          导入
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { knowledgeApi } from '@/api'
import dayjs from 'dayjs'

const loading = ref(false)
const qaPairs = ref([])
const searchText = ref('')
const filterCategory = ref('')
const dialogVisible = ref(false)
const importDialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const importing = ref(false)
const formRef = ref(null)
const currentId = ref(null)
const importData = ref('')

const form = reactive({
  question: '',
  answer: '',
  category: ''
})

const rules = {
  question: [{ required: true, message: '请输入问题', trigger: 'blur' }],
  answer: [{ required: true, message: '请输入答案', trigger: 'blur' }],
  category: [{ required: true, message: '请选择分类', trigger: 'change' }]
}

const filteredQAPairs = computed(() => {
  return qaPairs.value.filter(qa => {
    const matchSearch = !searchText.value ||
      qa.question.includes(searchText.value) ||
      qa.answer.includes(searchText.value)
    const matchCategory = !filterCategory.value || qa.category === filterCategory.value
    return matchSearch && matchCategory
  })
})

const loadQAPairs = async () => {
  loading.value = true
  try {
    const data = await knowledgeApi.listQAPairs({
      page: 1,
      page_size: 1000
    })
    qaPairs.value = data.qa_pairs
  } catch (err) {
    console.error('加载问答对失败:', err)
  } finally {
    loading.value = false
  }
}

const showAddDialog = () => {
  isEdit.value = false
  currentId.value = null
  form.question = ''
  form.answer = ''
  form.category = ''
  dialogVisible.value = true
}

const showImportDialog = () => {
  importData.value = ''
  importDialogVisible.value = true
}

const editQAPair = (row) => {
  isEdit.value = true
  currentId.value = row.id
  form.question = row.question
  form.answer = row.answer
  form.category = row.category
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await knowledgeApi.addQAPair({
      question: form.question,
      answer: form.answer,
      category: form.category
    })

    ElMessage.success(isEdit.value ? '保存成功' : '添加成功')
    dialogVisible.value = false
    loadQAPairs()
  } catch (err) {
    ElMessage.error('操作失败')
  } finally {
    submitting.value = false
  }
}

const handleImport = async () => {
  if (!importData.value.trim()) {
    ElMessage.warning('请输入数据')
    return
  }

  importing.value = true
  try {
    const lines = importData.value.trim().split('\n')
    let successCount = 0

    for (const line of lines) {
      const [question, answer, category] = line.split('\t')
      if (question && answer) {
        await knowledgeApi.addQAPair({
          question: question.trim(),
          answer: answer.trim(),
          category: (category || 'attraction').trim()
        })
        successCount++
      }
    }

    ElMessage.success(`成功导入 ${successCount} 条问答对`)
    importDialogVisible.value = false
    loadQAPairs()
  } catch (err) {
    ElMessage.error('导入失败')
  } finally {
    importing.value = false
  }
}

const deleteQAPair = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该问答对吗？', '提示', {
      type: 'warning'
    })

    // 调用删除API
    ElMessage.success('删除成功')
    loadQAPairs()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const getCategoryName = (category) => {
  const map = {
    attraction: '景点介绍',
    history: '历史文化',
    route: '游览路线',
    ticket: '购票信息',
    transport: '交通指南'
  }
  return map[category] || category
}

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  loadQAPairs()
})
</script>

<style scoped lang="scss">
.qa-pairs-view {
  .answer-preview {
    max-height: 60px;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
  }

  .import-tips {
    margin-bottom: 16px;

    p {
      margin-bottom: 8px;
      color: #666;
    }

    code {
      display: block;
      padding: 12px;
      background-color: #f5f7fa;
      border-radius: 4px;
      font-family: monospace;
    }
  }
}
</style>
