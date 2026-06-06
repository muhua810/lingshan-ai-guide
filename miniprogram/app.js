/**
 * 灵山胜境AI数字人导游 - 小程序主入口
 */

App({
  globalData: {
    // 用户信息
    userInfo: null,
    userId: null,
    openid: null,

    // 会话信息
    sessionId: null,

    // API配置
    apiBaseUrl: 'http://localhost:8000',

    // 数字人配置
    digitalHuman: {
      personality: 'default',
      voice: 'zh-CN-XiaoxiaoNeural',
      speed: 1.0,
      pitch: 1.0
    },

    // 当前位置
    currentLocation: null,

    // 情感状态
    emotionState: {
      current: 'neutral',
      history: []
    }
  },

  onLaunch() {
    console.log('小程序启动');

    // 初始化会话ID
    this.globalData.sessionId = this.generateSessionId();

    // 获取用户信息
    this.initUserInfo();

    // 获取位置信息
    this.initLocation();
  },

  /**
   * 生成会话ID
   */
  generateSessionId() {
    return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
  },

  /**
   * 初始化用户信息
   */
  initUserInfo() {
    // 从本地存储获取用户信息
    const userInfo = wx.getStorageSync('userInfo');
    const userId = wx.getStorageSync('userId');

    if (userInfo && userId) {
      this.globalData.userInfo = userInfo;
      this.globalData.userId = userId;
    } else {
      // 生成临时用户ID
      this.globalData.userId = 'user_' + Date.now();
      wx.setStorageSync('userId', this.globalData.userId);
    }
  },

  /**
   * 初始化位置信息
   */
  initLocation() {
    wx.getLocation({
      type: 'gcj02',
      success: (res) => {
        this.globalData.currentLocation = {
          latitude: res.latitude,
          longitude: res.longitude
        };
      },
      fail: (err) => {
        console.log('获取位置失败:', err);
      }
    });
  },

  /**
   * 获取用户信息
   */
  getUserProfile() {
    return new Promise((resolve, reject) => {
      wx.getUserProfile({
        desc: '用于个性化推荐',
        success: (res) => {
          this.globalData.userInfo = res.userInfo;
          wx.setStorageSync('userInfo', res.userInfo);
          resolve(res.userInfo);
        },
        fail: (err) => {
          reject(err);
        }
      });
    });
  },

  /**
   * 调用后端API
   */
  request(options) {
    const { url, method = 'GET', data = {} } = options;

    return new Promise((resolve, reject) => {
      wx.request({
        url: `${this.globalData.apiBaseUrl}${url}`,
        method: method,
        data: data,
        header: {
          'Content-Type': 'application/json'
        },
        success: (res) => {
          if (res.statusCode === 200) {
            resolve(res.data);
          } else {
            reject(new Error(`请求失败: ${res.statusCode}`));
          }
        },
        fail: (err) => {
          reject(err);
        }
      });
    });
  },

  /**
   * 上传文件
   */
  uploadFile(options) {
    const { url, filePath, name = 'file', formData = {} } = options;

    return new Promise((resolve, reject) => {
      wx.uploadFile({
        url: `${this.globalData.apiBaseUrl}${url}`,
        filePath: filePath,
        name: name,
        formData: formData,
        success: (res) => {
          if (res.statusCode === 200) {
            const data = JSON.parse(res.data);
            resolve(data);
          } else {
            reject(new Error(`上传失败: ${res.statusCode}`));
          }
        },
        fail: (err) => {
          reject(err);
        }
      });
    });
  },

  /**
   * 更新情感状态
   */
  updateEmotionState(emotion) {
    const { emotionState } = this.globalData;

    emotionState.current = emotion.emotion;
    emotionState.history.push({
      emotion: emotion.emotion,
      intensity: emotion.intensity,
      time: Date.now()
    });

    // 保留最近20条记录
    if (emotionState.history.length > 20) {
      emotionState.history = emotionState.history.slice(-20);
    }
  },

  /**
   * 获取当前情感状态
   */
  getEmotionState() {
    return this.globalData.emotionState;
  }
});
