/**
 * 对话页面 - 与AI数字人对话
 */

const app = getApp();

// 录音管理器
const recorderManager = wx.getRecorderManager();

// 音频播放器
const innerAudioContext = wx.createInnerAudioContext();

Page({
  data: {
    // 消息列表
    messages: [],
    scrollToMessage: '',

    // 输入模式
    inputMode: 'text', // text 或 voice
    inputText: '',
    inputFocus: false,

    // 录音状态
    isRecording: false,

    // 加载状态
    isLoading: false,

    // 数字人状态
    isOnline: true,
    statusText: '在线，随时为您服务',

    // 用户头像
    userAvatar: '/assets/images/default-avatar.png',

    // 情感提示
    emotionHint: '',

    // 欢迎时间
    welcomeTime: '',

    // 会话ID
    sessionId: ''
  },

  onLoad(options) {
    console.log('对话页面加载', options);

    // 初始化会话ID
    this.setData({
      sessionId: options.sessionId || app.globalData.sessionId,
      welcomeTime: this.formatTime(new Date())
    });

    // 加载历史消息
    if (options.sessionId) {
      this.loadHistory(options.sessionId);
    }

    // 初始化录音
    this.initRecorder();

    // 初始化音频播放
    this.initAudioPlayer();
  },

  onUnload() {
    // 停止录音
    if (this.data.isRecording) {
      recorderManager.stop();
    }

    // 停止音频播放
    innerAudioContext.stop();
  },

  /**
   * 初始化录音
   */
  initRecorder() {
    recorderManager.onStart(() => {
      console.log('录音开始');
      this.setData({ isRecording: true });
    });

    recorderManager.onStop((res) => {
      console.log('录音结束', res);
      this.setData({ isRecording: false });

      // 上传音频进行识别
      this.uploadAudio(res.tempFilePath);
    });

    recorderManager.onError((err) => {
      console.error('录音错误:', err);
      this.setData({ isRecording: false });
      wx.showToast({
        title: '录音失败，请重试',
        icon: 'none'
      });
    });
  },

  /**
   * 初始化音频播放器
   */
  initAudioPlayer() {
    innerAudioContext.onEnded(() => {
      console.log('音频播放结束');
      // 恢复数字人待机动画
      this.sendToDigitalHuman({ type: 'animation', action: 'idle' });
    });

    innerAudioContext.onError((err) => {
      console.error('音频播放错误:', err);
    });
  },

  /**
   * 加载历史消息
   */
  loadHistory(sessionId) {
    app.request({
      url: `/api/chat/history/${app.globalData.userId}`,
      data: { session_id: sessionId }
    }).then(data => {
      if (data && data.history) {
        const messages = data.history.map(msg => ({
          id: msg.id,
          role: msg.role,
          content: msg.content,
          time: this.formatTime(new Date(msg.created_at)),
          emotion: msg.emotion,
          audioUrl: msg.audio_url,
          phonemeTimings: msg.phoneme_timings
        }));

        this.setData({
          messages: messages,
          scrollToMessage: `msg-${messages[messages.length - 1].id}`
        });
      }
    }).catch(err => {
      console.log('加载历史消息失败:', err);
    });
  },

  /**
   * 切换输入模式
   */
  switchInputMode() {
    this.setData({
      inputMode: this.data.inputMode === 'text' ? 'voice' : 'text',
      inputFocus: this.data.inputMode === 'voice'
    });
  },

  /**
   * 输入文本
   */
  onInput(e) {
    this.setData({
      inputText: e.detail.value
    });
  },

  /**
   * 发送消息
   */
  sendMessage() {
    const { inputText, sessionId } = this.data;

    if (!inputText.trim()) {
      return;
    }

    // 添加用户消息
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputText,
      time: this.formatTime(new Date())
    };

    this.setData({
      messages: [...this.data.messages, userMessage],
      inputText: '',
      isLoading: true,
      scrollToMessage: `msg-${userMessage.id}`
    });

    // 调用后端API
    app.request({
      url: '/api/chat/text',
      method: 'POST',
      data: {
        user_id: app.globalData.userId,
        message: inputText,
        session_id: sessionId,
        content_type: 'text',
        location: app.globalData.currentLocation
      }
    }).then(data => {
      // 添加助手回复
      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: data.reply,
        time: this.formatTime(new Date()),
        emotion: data.emotion,
        audioUrl: data.audio_url,
        phonemeTimings: data.phoneme_timings,
        story: data.story,
        recommendation: data.recommendation
      };

      this.setData({
        messages: [...this.data.messages, assistantMessage],
        isLoading: false,
        scrollToMessage: `msg-${assistantMessage.id}`
      });

      // 更新情感状态
      app.updateEmotionState(data.emotion);

      // 更新情感提示
      this.updateEmotionHint(data.emotion);

      // 如果有音频，自动播放
      if (data.audio_url) {
        this.playVoice(data.audio_url, data.phoneme_timings);
      }

      // 保存到本地存储
      this.saveRecentConversation(inputText, data.reply);

    }).catch(err => {
      console.error('发送消息失败:', err);
      this.setData({ isLoading: false });

      wx.showToast({
        title: '发送失败，请重试',
        icon: 'none'
      });
    });
  },

  /**
   * 开始录音
   */
  startRecording() {
    wx.authorize({
      scope: 'scope.record',
      success: () => {
        recorderManager.start({
          format: 'pcm',
          sampleRate: 16000,
          numberOfChannels: 1
        });
      },
      fail: () => {
        wx.showToast({
          title: '请授权录音权限',
          icon: 'none'
        });
      }
    });
  },

  /**
   * 停止录音
   */
  stopRecording() {
    if (this.data.isRecording) {
      recorderManager.stop();
    }
  },

  /**
   * 取消录音
   */
  cancelRecording() {
    if (this.data.isRecording) {
      recorderManager.stop();
      this.setData({ isRecording: false });
    }
  },

  /**
   * 上传音频
   */
  uploadAudio(filePath) {
    this.setData({ isLoading: true });

    app.uploadFile({
      url: '/api/voice/chat',
      filePath: filePath,
      name: 'audio',
      formData: {
        user_id: app.globalData.userId,
        session_id: this.data.sessionId,
        location: JSON.stringify(app.globalData.currentLocation)
      }
    }).then(data => {
      // 添加用户消息（语音识别结果）
      const userMessage = {
        id: Date.now(),
        role: 'user',
        content: data.user_message || '[语音消息]',
        time: this.formatTime(new Date()),
        isVoice: true
      };

      // 添加助手回复
      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: data.reply,
        time: this.formatTime(new Date()),
        emotion: data.emotion,
        audioUrl: data.audio_url,
        phonemeTimings: data.phoneme_timings,
        story: data.story,
        recommendation: data.recommendation
      };

      this.setData({
        messages: [...this.data.messages, userMessage, assistantMessage],
        isLoading: false,
        scrollToMessage: `msg-${assistantMessage.id}`
      });

      // 更新情感状态
      app.updateEmotionState(data.emotion);

      // 播放语音回复
      if (data.audio_url) {
        this.playVoice(data.audio_url, data.phoneme_timings);
      }

    }).catch(err => {
      console.error('上传音频失败:', err);
      this.setData({ isLoading: false });

      wx.showToast({
        title: '语音识别失败，请重试',
        icon: 'none'
      });
    });
  },

  /**
   * 播放语音
   */
  playVoice(audioUrl, phonemeTimings) {
    // 播放音频
    innerAudioContext.src = audioUrl;
    innerAudioContext.play();

    // 发送口型同步数据到数字人
    if (phonemeTimings && phonemeTimings.length > 0) {
      this.sendToDigitalHuman({
        type: 'lipSync',
        timings: phonemeTimings
      });
    }

    // 发送说话动画
    this.sendToDigitalHuman({
      type: 'animation',
      action: 'speaking'
    });
  },

  /**
   * 发送消息到数字人WebView
   */
  sendToDigitalHuman(message) {
    // 通过web-view的postMessage发送
    // 注意：需要在WebView页面中监听message事件
    const webView = this.selectComponent('.digital-human-webview');
    if (webView) {
      webView.postMessage({
        data: message
      });
    }
  },

  /**
   * 更新情感提示
   */
  updateEmotionHint(emotion) {
    const hints = {
      'happy': '看起来您心情不错呢 😊',
      'excited': '您似乎很兴奋！',
      'confused': '有什么不明白的吗？',
      'tired': '您是不是走累了？',
      'upset': '抱歉让您不开心了',
      'neutral': ''
    };

    this.setData({
      emotionHint: hints[emotion.emotion] || ''
    });

    // 3秒后清除提示
    if (hints[emotion.emotion]) {
      setTimeout(() => {
        this.setData({ emotionHint: '' });
      }, 3000);
    }
  },

  /**
   * 保存最近对话
   */
  saveRecentConversation(userMessage, assistantReply) {
    let conversations = wx.getStorageSync('recentConversations') || [];

    // 添加新对话
    conversations.unshift({
      sessionId: this.data.sessionId,
      lastMessage: userMessage,
      reply: assistantReply,
      time: this.formatTime(new Date()),
      emotion: app.getEmotionState().current
    });

    // 保留最近10条
    conversations = conversations.slice(0, 10);

    wx.setStorageSync('recentConversations', conversations);
  },

  /**
   * 切换性格
   */
  switchPersonality() {
    wx.showActionSheet({
      itemList: ['活泼型', '知性型', '幽默型', '温柔型'],
      success: (res) => {
        const personalities = ['lively', 'intellectual', 'humorous', 'gentle'];
        const personality = personalities[res.tapIndex];

        app.globalData.digitalHuman.personality = personality;

        wx.showToast({
          title: '已切换性格',
          icon: 'success'
        });
      }
    });
  },

  /**
   * 显示设置
   */
  showSettings() {
    // TODO: 显示设置面板
    wx.showToast({
      title: '设置功能开发中',
      icon: 'none'
    });
  },

  /**
   * 查看故事
   */
  viewStory(e) {
    const storyId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/story/story?id=${storyId}`
    });
  },

  /**
   * 格式化时间
   */
  formatTime(date) {
    const hours = date.getHours().toString().padStart(2, '0');
    const minutes = date.getMinutes().toString().padStart(2, '0');
    return `${hours}:${minutes}`;
  }
});
