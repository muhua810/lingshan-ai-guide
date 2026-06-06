/**
 * 故事详情页面
 */

const app = getApp();

// 音频播放器
const innerAudioContext = wx.createInnerAudioContext();

Page({
  data: {
    // 故事信息
    story: null,

    // 播放状态
    isPlaying: false,
    currentTime: '00:00',
    totalTime: '00:00',
    progressPercent: 0,

    // 收藏状态
    isFavorite: false,

    // 显示完整内容
    showFullContent: false,

    // 相关故事
    relatedStories: []
  },

  onLoad(options) {
    console.log('故事页面加载', options);

    if (options.id) {
      this.loadStory(options.id);
    }

    // 初始化音频播放器
    this.initAudioPlayer();
  },

  onUnload() {
    // 停止音频播放
    innerAudioContext.stop();
  },

  /**
   * 加载故事
   */
  loadStory(storyId) {
    // 使用默认故事数据
    const defaultStories = {
      1: {
        id: 1,
        title: '玄奘法师与小灵山的渊源',
        subtitle: '唐贞观年间的历史传说',
        category: '历史',
        duration: 2,
        image: '/assets/images/stories/xuanzang.jpg',
        content: '唐贞观年间，玄奘法师西行取经归来，携大乘佛法东传，途经马山时，见此地"层峦丛翠，曲水净秀，山形酷似印度灵鹫山"，顿觉此地与佛法渊源深厚，遂将所译《大般若经》中的"灵鹫胜境"之名赐予此地，命名为"小灵山"，并嘱咐大弟子窥基法师在此住持道场，兴建小灵山庵，奠定了此地的佛教根基。\n\n寺院选址颇具禅意：背靠灵山主峰，面朝太湖三万顷碧波，左右青龙白虎二山环抱，形成"前有照、后有靠、左右有抱"的风水格局。小灵山庵历经数百年发展，至北宋大中祥符年间（1008-1016年），宋真宗赵恒赐额"祥符禅寺"，寺院规模不断扩大，成为江南名刹。\n\n此后千年间，祥符禅寺历经多次兴废：南宋时曾遭兵燹，元代重建；明代达到鼎盛，香火旺盛；清末民初再次毁于战火，仅存一棵千年银杏、一口六角古井和一段残垣断壁。1994年，"修复祥符禅寺、建造灵山大佛"工程奠基，开启了灵山胜境的新篇章。',
        attractions: [
          { id: 5, name: '祥符禅寺', image: '/assets/images/attractions/xiangfu_temple.jpg' },
          { id: 1, name: '灵山大佛', image: '/assets/images/attractions/lingshan_buddha.jpg' }
        ],
        audioUrl: '/assets/audio/stories/story1.mp3'
      },
      2: {
        id: 2,
        title: '灵山大佛的建造故事',
        subtitle: '五方五佛的东方传奇',
        category: '历史',
        duration: 1.5,
        image: '/assets/images/stories/buddha_construction.jpg',
        content: '灵山大佛的建造源于赵朴初先生的"五方五佛"理念。1994年，"修复祥符禅寺、建造灵山大佛"工程奠基，中国佛教协会会长赵朴初提出"五方五佛"之论，认为东方空缺，正待填补。\n\n灵山大佛高88米，用铜量700余吨，是目前世界上最高大的露天青铜释迦牟尼立像。大佛右手指天，称为"施无畏印"，代表除去众生痛苦；左手指地，称为"与愿印"，代表给予众生快乐。\n\n1997年11月15日，灵山大佛落成开光，成为景区标志性建筑。灵山大佛与香港天坛大佛、四川乐山大佛、山西云冈大佛、河南龙门大佛共同构成了中国佛教的五大佛像格局，象征着佛教文化在中国的广泛传播。',
        attractions: [
          { id: 1, name: '灵山大佛', image: '/assets/images/attractions/lingshan_buddha.jpg' }
        ],
        audioUrl: '/assets/audio/stories/story2.mp3'
      },
      3: {
        id: 3,
        title: '灵山梵宫：佛教艺术的卢浮宫',
        subtitle: '当代佛教艺术的巅峰之作',
        category: '艺术',
        duration: 2.5,
        image: '/assets/images/stories/palace_art.jpg',
        content: '灵山梵宫被誉为"佛教艺术的卢浮宫"，融合了菩提伽耶塔风格与中国石窟艺术，内部汇集了东阳木雕、敦煌壁画、扬州漆器、景泰蓝须弥灯、寿山石雕、景德镇青花斗彩缸等多种传统工艺。\n\n同时运用了光学、声学、力学等现代科技，打造出沉浸式的佛教文化体验。穹顶天象图依据敦煌壁画创作，展现了佛教宇宙观；《华藏世界》琉璃作品工艺精湛，七彩光芒令人叹为观止。\n\n灵山梵宫于2006-2009年建造，2009年1月1日正式开放。作为世界佛教论坛永久会址，灵山梵宫圣坛可容纳千人，成为佛教文化交流、学术研讨和艺术展示的重要场所。',
        attractions: [
          { id: 2, name: '灵山梵宫', image: '/assets/images/attractions/lingshan_palace.jpg' }
        ],
        audioUrl: '/assets/audio/stories/story3.mp3'
      }
    };

    const story = defaultStories[storyId] || defaultStories[1];

    this.setData({
      story: story,
      totalTime: this.formatDuration(story.duration * 60)
    });

    // 检查是否已收藏
    this.checkFavorite(storyId);

    // 加载相关故事
    this.loadRelatedStories(storyId);
  },

  /**
   * 初始化音频播放器
   */
  initAudioPlayer() {
    innerAudioContext.onTimeUpdate(() => {
      const currentTime = innerAudioContext.currentTime;
      const duration = innerAudioContext.duration;

      if (duration > 0) {
        this.setData({
          currentTime: this.formatTime(currentTime),
          progressPercent: (currentTime / duration) * 100
        });
      }
    });

    innerAudioContext.onEnded(() => {
      this.setData({
        isPlaying: false,
        progressPercent: 100
      });

      // 记录已听完
      this.recordListened();
    });

    innerAudioContext.onError((err) => {
      console.error('音频播放错误:', err);
      this.setData({ isPlaying: false });
    });
  },

  /**
   * 切换播放
   */
  togglePlay() {
    if (this.data.isPlaying) {
      innerAudioContext.pause();
      this.setData({ isPlaying: false });
    } else {
      if (this.data.story.audioUrl) {
        innerAudioContext.src = this.data.story.audioUrl;
        innerAudioContext.play();
        this.setData({ isPlaying: true });
      } else {
        // 使用TTS合成语音
        this.synthesizeAndPlay();
      }
    }
  },

  /**
   * 合成并播放语音
   */
  synthesizeAndPlay() {
    wx.showLoading({ title: '正在生成语音...' });

    app.request({
      url: '/api/voice/synthesize',
      method: 'POST',
      data: {
        text: this.data.story.content.substring(0, 500), // 限制长度
        voice: app.globalData.digitalHuman.voice,
        speed: app.globalData.digitalHuman.speed,
        emotion: 'story'
      }
    }).then(data => {
      wx.hideLoading();

      if (data.audio_url) {
        innerAudioContext.src = data.audio_url;
        innerAudioContext.play();
        this.setData({ isPlaying: true });
      }
    }).catch(err => {
      wx.hideLoading();
      console.error('语音合成失败:', err);

      wx.showToast({
        title: '语音生成失败',
        icon: 'none'
      });
    });
  },

  /**
   * 快退
   */
  rewind() {
    const currentTime = innerAudioContext.currentTime;
    innerAudioContext.seek(Math.max(0, currentTime - 15));
  },

  /**
   * 快进
   */
  forward() {
    const currentTime = innerAudioContext.currentTime;
    const duration = innerAudioContext.duration;
    innerAudioContext.seek(Math.min(duration, currentTime + 15));
  },

  /**
   * 切换收藏
   */
  toggleFavorite() {
    const { story, isFavorite } = this.data;
    let favorites = wx.getStorageSync('favoriteStories') || [];

    if (isFavorite) {
      // 取消收藏
      favorites = favorites.filter(id => id !== story.id);
      wx.showToast({ title: '已取消收藏', icon: 'success' });
    } else {
      // 添加收藏
      favorites.push(story.id);
      wx.showToast({ title: '已收藏', icon: 'success' });
    }

    wx.setStorageSync('favoriteStories', favorites);
    this.setData({ isFavorite: !isFavorite });
  },

  /**
   * 检查是否已收藏
   */
  checkFavorite(storyId) {
    const favorites = wx.getStorageSync('favoriteStories') || [];
    this.setData({
      isFavorite: favorites.includes(parseInt(storyId))
    });
  },

  /**
   * 分享故事
   */
  shareStory() {
    // 微信分享
    wx.showShareMenu({
      withShareTicket: true,
      menus: ['shareAppMessage', 'shareTimeline']
    });
  },

  /**
   * 问问小灵
   */
  askAboutStory() {
    const { story } = this.data;

    wx.navigateTo({
      url: `/pages/chat/chat?question=${encodeURIComponent(story.title)}`
    });
  },

  /**
   * 切换显示完整内容
   */
  toggleContent() {
    this.setData({
      showFullContent: !this.data.showFullContent
    });
  },

  /**
   * 查看景点
   */
  viewAttraction(e) {
    const attractionId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/attraction/attraction?id=${attractionId}`
    });
  },

  /**
   * 查看相关故事
   */
  viewRelatedStory(e) {
    const storyId = e.currentTarget.dataset.id;
    wx.redirectTo({
      url: `/pages/story/story?id=${storyId}`
    });
  },

  /**
   * 加载相关故事
   */
  loadRelatedStories(storyId) {
    // 使用默认相关故事
    const relatedStories = [
      { id: 2, title: '灵山大佛的建造故事', category: '历史', duration: 1.5 },
      { id: 3, title: '灵山梵宫：佛教艺术的卢浮宫', category: '艺术', duration: 2.5 }
    ].filter(s => s.id !== parseInt(storyId));

    this.setData({ relatedStories });
  },

  /**
   * 记录已听完
   */
  recordListened() {
    const { story } = this.data;
    let listened = wx.getStorageSync('listenedStories') || [];

    if (!listened.includes(story.id)) {
      listened.push(story.id);
      wx.setStorageSync('listenedStories', listened);
    }
  },

  /**
   * 格式化时间（秒 -> mm:ss）
   */
  formatTime(seconds) {
    const mins = Math.floor(seconds / 60).toString().padStart(2, '0');
    const secs = Math.floor(seconds % 60).toString().padStart(2, '0');
    return `${mins}:${secs}`;
  },

  /**
   * 格式化时长（分钟 -> mm:ss）
   */
  formatDuration(minutes) {
    const mins = Math.floor(minutes).toString().padStart(2, '0');
    const secs = Math.floor((minutes % 1) * 60).toString().padStart(2, '0');
    return `${mins}:${secs}`;
  },

  /**
   * 分享给朋友
   */
  onShareAppMessage() {
    const { story } = this.data;
    return {
      title: story.title,
      path: `/pages/story/story?id=${story.id}`,
      imageUrl: story.image
    };
  }
});
