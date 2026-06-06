<template>
  <div class="documents-view">
    <div class="page-header">
      <h2>文档管理</h2>
      <p>管理知识库中的文档，支持上传、编辑和删除操作</p>
    </div>

    <!-- 操作栏 -->
    <div class="filter-bar">
      <el-input
        v-model="searchText"
        placeholder="搜索文档..."
        prefix-icon="Search"
        clearable
        style="width: 300px"
        @input="handleSearch"
      />

      <el-select v-model="filterCategory" placeholder="选择分类" clearable style="width: 150px">
        <el-option label="景点介绍" value="attraction" />
        <el-option label="历史文化" value="history" />
        <el-option label="游览路线" value="route" />
        <el-option label="常见问题" value="faq" />
      </el-select>

      <el-button type="primary" @click="showUploadDialog">
        <el-icon><Upload /></el-icon>
        上传文档
      </el-button>
    </div>

    <!-- 文档列表 -->
    <div class="table-container">
      <el-table :data="documents" v-loading="loading" style="width: 100%">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="文档标题" min-width="200" />
        <el-table-column prop="category" label="分类" width="120">
          <template #default="{ row }">
            <el-tag :type="getCategoryType(row.category)">
              {{ getCategoryName(row.category) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="chunks_count" label="分块数" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'processed' ? 'success' : 'warning'">
              {{ row.status === 'processed' ? '已处理' : '处理中' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewDocument(row)">
              查看
            </el-button>
            <el-button type="danger" link @click="deleteDocument(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>

    <!-- 上传对话框 -->
    <el-dialog
      v-model="uploadDialogVisible"
      title="上传文档"
      width="600px"
    >
      <el-form :model="uploadForm" label-width="100px">
        <el-form-item label="文档标题" required>
          <el-input v-model="uploadForm.title" placeholder="请输入文档标题" />
        </el-form-item>

        <el-form-item label="文档分类" required>
          <el-select v-model="uploadForm.category" placeholder="选择分类">
            <el-option label="景点介绍" value="attraction" />
            <el-option label="历史文化" value="history" />
            <el-option label="游览路线" value="route" />
            <el-option label="常见问题" value="faq" />
          </el-select>
        </el-form-item>

        <el-form-item label="文档来源">
          <el-input v-model="uploadForm.source" placeholder="请输入文档来源" />
        </el-form-item>

        <el-form-item label="上传方式">
          <el-radio-group v-model="uploadType">
            <el-radio label="file">上传文件</el-radio>
            <el-radio label="text">输入文本</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item v-if="uploadType === 'file'" label="选择文件">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            accept=".txt,.pdf,.docx,.md"
            :on-change="handleFileChange"
          >
            <el-button type="primary">选择文件</el-button>
            <template #tip>
              <div class="el-upload__tip">支持 txt、pdf、docx、md 格式</div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item v-else label="文档内容">
          <el-input
            v-model="uploadForm.content"
            type="textarea"
            :rows="10"
            placeholder="请输入文档内容"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="uploadDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="uploading" @click="handleUpload">
          上传
        </el-button>
      </template>
    </el-dialog>

    <!-- 查看文档对话框 -->
    <el-dialog
      v-model="viewDialogVisible"
      title="文档详情"
      width="800px"
    >
      <div v-if="currentDocument" class="document-detail">
        <h3>{{ currentDocument.title }}</h3>
        <div class="document-meta">
          <el-tag>{{ getCategoryName(currentDocument.category) }}</el-tag>
          <span>分块数：{{ currentDocument.chunks_count }}</span>
          <span>创建时间：{{ formatDate(currentDocument.created_at) }}</span>
        </div>
        <el-divider />
        <div class="document-content">
          {{ currentDocument.content }}
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { knowledgeApi } from '@/api'
import dayjs from 'dayjs'

const loading = ref(false)
const documents = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const searchText = ref('')
const filterCategory = ref('')

const uploadDialogVisible = ref(false)
const viewDialogVisible = ref(false)
const uploading = ref(false)
const uploadType = ref('file')
const currentDocument = ref(null)
const uploadRef = ref(null)
const selectedFile = ref(null)

const uploadForm = reactive({
  title: '',
  category: '',
  source: '',
  content: ''
})

const loadDocuments = async () => {
  loading.value = true
  try {
    const data = await knowledgeApi.listDocuments({
      page: currentPage.value,
      page_size: pageSize.value,
      category: filterCategory.value || undefined
    })
    documents.value = data.documents
    total.value = data.total
  } catch (err) {
    console.error('加载文档失败:', err)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  loadDocuments()
}

const handleSizeChange = (size) => {
  pageSize.value = size
  loadDocuments()
}

const handleCurrentChange = (page) => {
  currentPage.value = page
  loadDocuments()
}

const showUploadDialog = () => {
  uploadForm.title = ''
  uploadForm.category = ''
  uploadForm.source = ''
  uploadForm.content = ''
  selectedFile.value = null
  uploadDialogVisible.value = true
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const handleUpload = async () => {
  if (!uploadForm.title || !uploadForm.category) {
    ElMessage.warning('请填写必填项')
    return
  }

  uploading.value = true
  try {
    if (uploadType.value === 'file') {
      if (!selectedFile.value) {
        ElMessage.warning('请选择文件')
        return
      }

      const formData = new FormData()
      formData.append('file', selectedFile.value)
      formData.append('title', uploadForm.title)
      formData.append('category', uploadForm.category)
      formData.append('source', uploadForm.source)

      await knowledgeApi.uploadDocument(formData)
    } else {
      if (!uploadForm.content) {
        ElMessage.warning('请输入文档内容')
        return
      }

      await knowledgeApi.uploadText({
        title: uploadForm.title,
        category: uploadForm.category,
        source: uploadForm.source,
        content: uploadForm.content
      })
    }

    ElMessage.success('上传成功')
    uploadDialogVisible.value = false
    loadDocuments()
  } catch (err) {
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}

const viewDocument = async (row) => {
  try {
    const data = await knowledgeApi.getDocument(row.id)
    currentDocument.value = data
    viewDialogVisible.value = true
  } catch (err) {
    ElMessage.error('获取文档详情失败')
  }
}

const deleteDocument = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该文档吗？', '提示', {
      type: 'warning'
    })

    await knowledgeApi.deleteDocument(row.id)
    ElMessage.success('删除成功')
    loadDocuments()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const getCategoryType = (category) => {
  const map = {
    attraction: '',
    history: 'success',
    route: 'warning',
    faq: 'info'
  }
  return map[category] || ''
}

const getCategoryName = (category) => {
  const map = {
    attraction: '景点介绍',
    history: '历史文化',
    route: '游览路线',
    faq: '常见问题'
  }
  return map[category] || category
}

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  loadDocuments()
})
</script>

<style scoped lang="scss">
.documents-view {
  .document-detail {
    h3 {
      font-size: 18px;
      margin-bottom: 16px;
    }

    .document-meta {
      display: flex;
      align-items: center;
      gap: 16px;
      color: #666;
      font-size: 14px;
    }

    .document-content {
      max-height: 400px;
      overflow-y: auto;
      line-height: 1.8;
      color: #333;
      white-space: pre-wrap;
    }
  }
}
</style>
