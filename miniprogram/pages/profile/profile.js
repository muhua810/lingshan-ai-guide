/**
 * 个人中心页面
 */

const app = getApp();

Page({
  data: {
    // 用户信息
    userInfo: null,

    // 统计数据
    visitCount: 0,
    conversationCount: 0,
    storyCount: 0,

    // 数字人设置
    personalityText: '默认',
    voiceText: '晓晓',
    cacheSize: '0MB'
  },

  onLoad() {
    console.log('个人中心页面加载');
    this.loadUserInfo();
    this.loadStats();
    this.loadSettings();
    this.calculateCacheSize();
  },

  onShow() {
    this.loadUserInfo();
    this.loadStats();
  },

  /**
   * 加载用户信息
   */
  loadUserInfo() {
    const userInfo = app.globalData.userInfo || wx.getStorageSync('userInfo');
    this.setData({ userInfo });
  },

  /**
   * 加载统计数据
   */
  loadStats() {
    // 从本地存储获取
    const visitCount = wx.getStorageSync('visitCount') || 0;
    const conversations = wx.getStorageSync('recentConversations') || [];
    const stories = wx.getStorageSync('listenedStories') || [];

    this.setData({
      visitCount: visitCount,
      conversationCount: conversations.length,
      storyCount: stories.length
    });

    // 从服务器获取
    if (app.globalData.userId) {
      app.request({
        url: `/api/analytics/user/${app.globalData.userId}`
      }).then(data => {
        if (data) {
          this.setData({
            visitCount: data.profile?.total_visits || visitCount,
            conversationCount: data.conversation_count || conversations.length
          });
        }
      }).catch(err => {
        console.log('获取统计数据失败:', err);
      });
    }
  },

  /**
   * 加载设置
   */
  loadSettings() {
    const personality = app.globalData.digitalHuman.personality;
    const personalityMap = {
      'default': '默认',
      'lively': '活泼型',
      'intellectual': '知性型',
      'humorous': '幽默型',
      'gentle': '温柔型'
    };

    const voice = app.globalData.digitalHuman.voice;
    const voiceMap = {
      'zh-CN-XiaoxiaoNeural': '晓晓',
      'zh-CN-XiaoyiNeural': '晓伊',
      'zh-CN-YunxiNeural': '云希',
      'zh-CN-YunjianNeural': '云健'
    };

    this.setData({
      personalityText: personalityMap[personality] || '默认',
      voiceText: voiceMap[voice] || '晓晓'
    });
  },

  /**
   * 计算缓存大小
   */
  calculateCacheSize() {
    try {
      const res = wx.getStorageInfoSync();
      const sizeMB = (res.currentSize / 1024).toFixed(2);
      this.setData({
        cacheSize: `${sizeMB}MB`
      });
    } catch (err) {
      console.log('获取缓存大小失败:', err);
    }
  },

  /**
   * 查看对话历史
   */
  viewHistory() {
    wx.navigateTo({
      url: '/pages/history/history'
    });
  },

  /**
   * 查看收藏
   */
  viewFavorites() {
    wx.navigateTo({
      url: '/pages/favorites/favorites'
    });
  },

  /**
   * 查看过的故事
   */
  viewStories() {
    wx.navigateTo({
      url: '/pages/stories/stories'
    });
  },

  /**
   * 查看路线
   */
  viewRoutes() {
    wx.navigateTo({
      url: '/pages/routes/routes'
    });
  },

  /**
   * 切换性格
   */
  switchPersonality() {
    wx.showActionSheet({
      itemList: ['默认', '活泼型', '知性型', '幽默型', '温柔型'],
      success: (res) => {
        const personalities = ['default', 'lively', 'intellectual', 'humorous', 'gentle'];
        const personality = personalities[res.tapIndex];

        app.globalData.digitalHuman.personality = personality;
        wx.setStorageSync('personality', personality);

        this.loadSettings();

        wx.showToast({
          title: '已切换性格',
          icon: 'success'
        });
      }
    });
  },

  /**
   * 切换语音
   */
  switchVoice() {
    wx.showActionSheet({
      itemList: ['晓晓（活泼）', '晓伊（温柔）', '云希（沉稳）', '云健（活力）'],
      success: (res) => {
        const voices = [
          'zh-CN-XiaoxiaoNeural',
          'zh-CN-XiaoyiNeural',
          'zh-CN-YunxiNeural',
          'zh-CN-YunjianNeural'
        ];
        const voice = voices[res.tapIndex];

        app.globalData.digitalHuman.voice = voice;
        wx.setStorageSync('voice', voice);

        this.loadSettings();

        wx.showToast({
          title: '已切换语音',
          icon: 'success'
        });
      }
    });
  },

  /**
   * 显示设置
   */
  showSettings() {
    wx.showToast({
      title: '设置功能开发中',
      icon: 'none'
    });
  },

  /**
   * 查看关于
   */
  viewAbout() {
    wx.showModal({
      title: '关于我们',
      content: '灵山胜境AI数字人导游\n\n本项目为2026年软件杯大赛A5赛题参赛作品，旨在利用AI数字人技术为游客提供智能、互动、个性化的景区导览服务。\n\n技术支持：通义千问、Whisper、Edge-TTS、Live2D',
      showCancel: false,
      confirmText: '知道了'
    });
  },

  /**
   * 意见反馈
   */
  viewFeedback() {
    wx.showModal({
      title: '意见反馈',
      content: '感谢您的使用！如有任何建议或问题，请通过以下方式联系我们：\n\n邮箱：feedback@lingshan-ai.com\n微信：lingshan-ai',
      showCancel: false,
      confirmText: '知道了'
    });
  },

  /**
   * 清除缓存
   */
  clearCache() {
    wx.showModal({
      title: '清除缓存',
      content: '确定要清除所有缓存吗？这将删除本地存储的对话历史、收藏等数据。',
      success: (res) => {
        if (res.confirm) {
          try {
            wx.clearStorageSync();
            this.setData({
              cacheSize: '0MB',
              visitCount: 0,
              conversationCount: 0,
              storyCount: 0
            });

            wx.showToast({
              title: '缓存已清除',
              icon: 'success'
            });
          } catch (err) {
            console.log('清除缓存失败:', err);
            wx.showToast({
              title: '清除失败',
              icon: 'none'
            });
          }
        }
      }
    });
  }
});
