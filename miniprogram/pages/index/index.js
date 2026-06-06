/**
 * 首页 - 数字人交互主界面
 */

const app = getApp();

Page({
  data: {
    // 问候语
    greeting: '你好',
    welcomeMessage: '欢迎来到灵山胜境',

    // 天气信息
    weather: '晴朗 25°C',

    // 情感状态
    emotionClass: 'neutral',
    emotionText: '平静',

    // 热门景点
    hotAttractions: [
      {
        id: 1,
        name: '灵山大佛',
        description: '世界最高露天青铜立像',
        image: '/assets/images/attractions/lingshan_buddha.jpg',
        tags: ['历史', '祈福']
      },
      {
        id: 2,
        name: '灵山梵宫',
        description: '佛教艺术的卢浮宫',
        image: '/assets/images/attractions/lingshan_palace.jpg',
        tags: ['艺术', '建筑']
      },
      {
        id: 3,
        name: '九龙灌浴',
        description: '佛陀诞生的神圣再现',
        image: '/assets/images/attractions/nine_dragons.jpg',
        tags: ['表演', '亲子']
      },
      {
        id: 4,
        name: '五印坛城',
        description: '藏传佛教文化的瑰宝',
        image: '/assets/images/attractions/five_mudra.jpg',
        tags: ['文化', '祈福']
      }
    ],

    // 最近对话
    recentConversations: [],

    // 今日故事
    todayStory: {
      id: 1,
      title: '玄奘法师与小灵山的渊源',
      preview: '唐贞观年间，玄奘法师西行取经归来，途经马山时，见此地"层峦丛翠，曲水净秀"...',
      category: '历史',
      duration: 2
    }
  },

  onLoad() {
    console.log('首页加载');
    this.initGreeting();
    this.loadRecentConversations();
    this.loadTodayStory();
  },

  onShow() {
    console.log('首页显示');
    this.updateEmotionDisplay();
  },

  /**
   * 初始化问候语
   */
  initGreeting() {
    const hour = new Date().getHours();
    let greeting = '你好';

    if (hour < 6) {
      greeting = '夜深了';
    } else if (hour < 12) {
      greeting = '早上好';
    } else if (hour < 14) {
      greeting = '中午好';
    } else if (hour < 18) {
      greeting = '下午好';
    } else {
      greeting = '晚上好';
    }

    this.setData({ greeting });
  },

  /**
   * 加载最近对话
   */
  loadRecentConversations() {
    // 从本地存储获取
    const conversations = wx.getStorageSync('recentConversations') || [];

    this.setData({
      recentConversations: conversations.slice(0, 5)
    });
  },

  /**
   * 加载今日故事
   */
  loadTodayStory() {
    // 从后端获取今日推荐故事
    app.request({
      url: '/api/stories/today'
    }).then(data => {
      if (data) {
        this.setData({ todayStory: data });
      }
    }).catch(err => {
      console.log('获取今日故事失败:', err);
    });
  },

  /**
   * 更新情感显示
   */
  updateEmotionDisplay() {
    const emotionState = app.getEmotionState();
    const emotionMap = {
      'happy': { class: 'happy', text: '开心' },
      'excited': { class: 'happy', text: '兴奋' },
      'neutral': { class: 'neutral', text: '平静' },
      'confused': { class: 'neutral', text: '困惑' },
      'tired': { class: 'sad', text: '疲惫' },
      'upset': { class: 'sad', text: '不开心' }
    };

    const emotion = emotionMap[emotionState.current] || emotionMap['neutral'];

    this.setData({
      emotionClass: emotion.class,
      emotionText: emotion.text
    });
  },

  /**
   * 开始语音对话
   */
  startVoiceChat() {
    wx.navigateTo({
      url: '/pages/chat/chat?mode=voice'
    });
  },

  /**
   * 开始文字对话
   */
  startTextChat() {
    wx.navigateTo({
      url: '/pages/chat/chat?mode=text'
    });
  },

  /**
   * 查看故事
   */
  viewStory(e) {
    const storyId = e.currentTarget.dataset.id || this.data.todayStory.id;
    wx.navigateTo({
      url: `/pages/story/story?id=${storyId}`
    });
  },

  /**
   * 查看路线推荐
   */
  viewRecommendation() {
    wx.navigateTo({
      url: '/pages/map/map?mode=recommendation'
    });
  },

  /**
   * 查看景点详情
   */
  viewAttraction(e) {
    const attractionId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/attraction/attraction?id=${attractionId}`
    });
  },

  /**
   * 查看所有景点
   */
  viewAllAttractions() {
    wx.switchTab({
      url: '/pages/map/map'
    });
  },

  /**
   * 查看所有对话
   */
  viewAllConversations() {
    wx.switchTab({
      url: '/pages/chat/chat'
    });
  },

  /**
   * 继续对话
   */
  continueConversation(e) {
    const sessionId = e.currentTarget.dataset.sessionId;
    wx.navigateTo({
      url: `/pages/chat/chat?sessionId=${sessionId}`
    });
  },

  /**
   * 数字人消息回调
   */
  onDigitalHumanMessage(e) {
    console.log('数字人消息:', e.detail);
    // 处理来自WebView的消息
  }
});
