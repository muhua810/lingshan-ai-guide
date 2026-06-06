/**
 * 景区导览页面
 */

const app = getApp();

Page({
  data: {
    // 地图中心点（灵山胜境）
    mapCenter: {
      longitude: 120.0923,
      latitude: 31.4256
    },
    mapScale: 16,

    // 景点标记
    markers: [],

    // 路线
    polyline: [],

    // 搜索
    searchText: '',

    // 路线面板
    showRoutePanel: false,
    routes: [],
    selectedRoute: null,

    // 景点详情面板
    showAttractionPanel: false,
    selectedAttraction: null,

    // 景点数据
    attractions: [
      {
        id: 1,
        name: '灵山大佛',
        category: '佛教文化',
        description: '世界最高露天青铜释迦牟尼立像，高88米，用铜量700余吨。',
        image: '/assets/images/attractions/lingshan_buddha.jpg',
        latitude: 31.4256,
        longitude: 120.0923,
        rating: 4.8,
        highlights: ['世界最高露天青铜立像', '五方五佛理念', '216级台阶'],
        openingHours: '07:00-17:30',
        ticketPrice: 210,
        visitDuration: 1.5,
        tags: ['历史', '文化', '佛教', '祈福']
      },
      {
        id: 2,
        name: '灵山梵宫',
        category: '艺术建筑',
        description: '被誉为"佛教艺术的卢浮宫"，融合多种传统工艺。',
        image: '/assets/images/attractions/lingshan_palace.jpg',
        latitude: 31.4248,
        longitude: 120.0935,
        rating: 4.9,
        highlights: ['佛教艺术的卢浮宫', '穹顶天象图', '《华藏世界》琉璃作品'],
        openingHours: '07:00-17:30',
        ticketPrice: 210,
        visitDuration: 2.0,
        tags: ['艺术', '建筑', '文化']
      },
      {
        id: 3,
        name: '九龙灌浴',
        category: '动态景观',
        description: '佛陀诞生的神圣再现，九龙吐水表演。',
        image: '/assets/images/attractions/nine_dragons.jpg',
        latitude: 31.4252,
        longitude: 120.0918,
        rating: 4.7,
        highlights: ['佛陀诞生场景', '九龙吐水表演', '花开见佛'],
        openingHours: '07:00-17:30',
        ticketPrice: 210,
        visitDuration: 0.5,
        tags: ['表演', '亲子', '趣味']
      },
      {
        id: 4,
        name: '五印坛城',
        category: '藏传佛教',
        description: '藏传佛教文化的瑰宝，展示藏传佛教文化特色。',
        image: '/assets/images/attractions/five_mudra.jpg',
        latitude: 31.4245,
        longitude: 120.0940,
        rating: 4.6,
        highlights: ['藏传佛教文化', '转经筒祈福', '唐卡艺术'],
        openingHours: '07:00-17:30',
        ticketPrice: 210,
        visitDuration: 1.0,
        tags: ['文化', '祈福', '体验']
      },
      {
        id: 5,
        name: '祥符禅寺',
        category: '古刹',
        description: '千年古刹，距今已有1300多年历史。',
        image: '/assets/images/attractions/xiangfu_temple.jpg',
        latitude: 31.4250,
        longitude: 120.0925,
        rating: 4.7,
        highlights: ['千年古刹', '玄奘法师渊源', '古井银杏'],
        openingHours: '07:00-17:30',
        ticketPrice: 210,
        visitDuration: 1.0,
        tags: ['历史', '佛教', '文化']
      }
    ]
  },

  onLoad(options) {
    console.log('导览页面加载', options);

    // 初始化地图标记
    this.initMarkers();

    // 加载路线推荐
    this.loadRoutes();

    // 检查是否需要显示路线面板
    if (options.mode === 'recommendation') {
      this.showRoutes();
    }
  },

  onShow() {
    // 获取当前位置
    this.getCurrentLocation();
  },

  /**
   * 初始化地图标记
   */
  initMarkers() {
    const markers = this.data.attractions.map(attraction => ({
      id: attraction.id,
      longitude: attraction.longitude,
      latitude: attraction.latitude,
      title: attraction.name,
      iconPath: '/assets/icons/marker.png',
      width: 30,
      height: 30,
      callout: {
        content: attraction.name,
        color: '#333333',
        fontSize: 14,
        borderRadius: 8,
        borderWidth: 1,
        borderColor: '#e8f0fe',
        bgColor: '#ffffff',
        padding: 8,
        display: 'BYCLICK'
      }
    }));

    this.setData({ markers });
  },

  /**
   * 加载路线推荐
   */
  loadRoutes() {
    app.request({
      url: '/api/routes/predefined'
    }).then(data => {
      if (data && data.routes) {
        this.setData({ routes: data.routes });
      }
    }).catch(err => {
      console.log('加载路线失败:', err);

      // 使用默认路线
      this.setData({
        routes: [
          {
            id: 1,
            name: '历史文化爱好者路线',
            description: '深度体验灵山胜境的佛教文化与历史底蕴',
            duration: 6,
            attractions: ['灵山大照壁', '祥符禅寺', '灵山大佛', '灵山梵宫', '五印坛城'],
            tags: ['历史', '文化', '佛教']
          },
          {
            id: 2,
            name: '自然风光爱好者路线',
            description: '欣赏灵山胜境的自然美景与禅意园林',
            duration: 5,
            attractions: ['佛足坛', '九龙灌浴', '菩提大道', '灵山大佛', '曼飞龙塔'],
            tags: ['自然', '风光', '摄影']
          },
          {
            id: 3,
            name: '亲子家庭路线',
            description: '轻松愉快的家庭游览路线',
            duration: 4,
            attractions: ['九龙灌浴', '佛手广场', '百子戏弥勒', '灵山梵宫', '五印坛城'],
            tags: ['亲子', '互动', '趣味']
          }
        ]
      });
    });
  },

  /**
   * 获取当前位置
   */
  getCurrentLocation() {
    wx.getLocation({
      type: 'gcj02',
      success: (res) => {
        this.setData({
          'mapCenter.latitude': res.latitude,
          'mapCenter.longitude': res.longitude
        });
      }
    });
  },

  /**
   * 点击标记
   */
  onMarkerTap(e) {
    const markerId = e.markerId;
    const attraction = this.data.attractions.find(a => a.id === markerId);

    if (attraction) {
      this.setData({
        selectedAttraction: attraction,
        showAttractionPanel: true
      });
    }
  },

  /**
   * 地图移动
   */
  onMapMove(e) {
    // 可以在这里处理地图移动事件
  },

  /**
   * 搜索输入
   */
  onSearchInput(e) {
    this.setData({
      searchText: e.detail.value
    });
  },

  /**
   * 搜索
   */
  onSearch() {
    const { searchText, attractions } = this.data;

    if (!searchText.trim()) {
      return;
    }

    // 简单的搜索逻辑
    const results = attractions.filter(a =>
      a.name.includes(searchText) ||
      a.description.includes(searchText) ||
      a.tags.some(tag => tag.includes(searchText))
    );

    if (results.length > 0) {
      // 显示第一个结果
      this.setData({
        selectedAttraction: results[0],
        showAttractionPanel: true,
        'mapCenter.latitude': results[0].latitude,
        'mapCenter.longitude': results[0].longitude
      });
    } else {
      wx.showToast({
        title: '未找到相关景点',
        icon: 'none'
      });
    }
  },

  /**
   * 显示路线面板
   */
  showRoutes() {
    this.setData({
      showRoutePanel: true,
      showAttractionPanel: false
    });
  },

  /**
   * 关闭路线面板
   */
  closeRoutePanel() {
    this.setData({
      showRoutePanel: false
    });
  },

  /**
   * 选择路线
   */
  selectRoute(e) {
    const routeId = e.currentTarget.dataset.id;
    this.setData({
      selectedRoute: routeId
    });
  },

  /**
   * 开始导航
   */
  startNavigation() {
    const { selectedRoute, routes } = this.data;

    if (!selectedRoute) {
      wx.showToast({
        title: '请先选择路线',
        icon: 'none'
      });
      return;
    }

    const route = routes.find(r => r.id === selectedRoute);

    if (route) {
      // 绘制路线
      this.drawRoute(route);

      // 关闭面板
      this.setData({
        showRoutePanel: false
      });

      wx.showToast({
        title: `已选择：${route.name}`,
        icon: 'success'
      });
    }
  },

  /**
   * 绘制路线
   */
  drawRoute(route) {
    // 这里简化处理，实际应该调用地图API获取路线
    const points = route.attractions.map(name => {
      const attraction = this.data.attractions.find(a => a.name === name);
      if (attraction) {
        return {
          longitude: attraction.longitude,
          latitude: attraction.latitude
        };
      }
      return null;
    }).filter(Boolean);

    if (points.length > 1) {
      this.setData({
        polyline: [{
          points: points,
          color: '#1a73e8',
          width: 4,
          arrowLine: true
        }]
      });
    }
  },

  /**
   * 关闭景点详情面板
   */
  closeAttractionPanel() {
    this.setData({
      showAttractionPanel: false
    });
  },

  /**
   * 问问小灵
   */
  askAboutAttraction() {
    const { selectedAttraction } = this.data;

    if (selectedAttraction) {
      wx.navigateTo({
        url: `/pages/chat/chat?question=${encodeURIComponent(selectedAttraction.name + '的介绍')}`
      });
    }
  },

  /**
   * 导航前往
   */
  navigateToAttraction() {
    const { selectedAttraction } = this.data;

    if (selectedAttraction) {
      wx.openLocation({
        latitude: selectedAttraction.latitude,
        longitude: selectedAttraction.longitude,
        name: selectedAttraction.name,
        scale: 18
      });
    }
  },

  /**
   * 定位到当前位置
   */
  locateMe() {
    this.getCurrentLocation();
  },

  /**
   * 语音导览
   */
  voiceGuide() {
    wx.navigateTo({
      url: '/pages/chat/chat?mode=voice'
    });
  }
});
