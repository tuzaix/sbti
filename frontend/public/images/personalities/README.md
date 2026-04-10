# 人格图片占位符

由于无法直接访问 sbti.world 的图片资源，这里提供27种人格的占位符图片方案。

## 建议方案

1. **使用文字图标**: 在结果页面使用人格代码作为图标显示
2. **创建简单图标**: 使用CSS和文字创建简单的人格图标
3. **下载原图**: 手动访问 sbti.world 完成测试后，保存对应的人格图片

## 当前实现

前端代码中已经使用人格代码作为临时图标：
```html
<div class="personality-image">
  {{ result.code }}
</div>
```

## 文件结构

当获得图片后，请将图片命名为对应的人格代码，放在以下目录：
```
frontend/public/images/personalities/
├── BOSS.jpg      # 领导者
├── MUM.jpg       # 妈妈型
├── FAKE.jpg      # 伪人
├── Dior-s.jpg    # 屌丝
├── DEAD.jpg      # 死者
├── ZZZZ.jpg      # 装死者
├── GOGO.jpg      # 行者
├── FUCK.jpg      # 草者
├── CTRL.jpg      # 拿捏者
├── HHHH.jpg      # 傻乐者
├── SEXY.jpg      # 尤物
├── OJBK.jpg      # 无所谓人
├── JOKE-R.jpg    # 小丑
├── POOR.jpg      # 贫穷者
├── OH-NO.jpg     # 哦不人
├── MONK.jpg      # 僧人
├── SHIT.jpg      # 狗屎人
├── THAN-K.jpg    # 感恩者
├── MALO.jpg      # 吗喽
├── ATM-er.jpg    # 送钱者
├── THIN-K.jpg    # 思考者
├── SOLO.jpg      # 孤儿
├── LOVE-R.jpg    # 多情者
├── WOC!.jpg      # 握草人
├── IMSB.jpg      # 自我攻击者
├── IMFW.jpg      # 废物
└── DRUNK.jpg     # 酒鬼（隐藏人格）
```

## 更新前端代码

当前代码已更新支持PNG格式图片显示，在 `App.vue` 中：
```html
<div class="personality-image">
  <img :src="`/images/personalities/${result.code}.png`" :alt="result.name" @error="handleImageError">
</div>
```

## 图片显示优化

- **显示方式**: 矩形显示，展示图片全部内容
- **图片尺寸**: 自适应宽度，最大宽度300px
- **样式效果**: 圆角边框 + 阴影效果
- **支持格式**: PNG (推荐)、JPG、JPEG
- **命名规则**: 使用人格代码命名，如 `BOSS.png`, `MUM.png` 等
- **备用方案**: 如果图片加载失败，会自动显示人格代码文字（矩形样式）

## 文件结构 (PNG格式)
```
frontend/public/images/personalities/
├── BOSS.png      # 领导者
├── MUM.png       # 妈妈型
├── FAKE.png      # 伪人
├── Dior-s.png    # 屌丝
├── DEAD.png      # 死者
├── ZZZZ.png      # 装死者
├── GOGO.png      # 行者
├── FUCK.png      # 草者
├── CTRL.png      # 拿捏者
├── HHHH.png      # 傻乐者
├── SEXY.png      # 尤物
├── OJBK.png      # 无所谓人
├── JOKE-R.png    # 小丑
├── POOR.png      # 贫穷者
├── OH-NO.png     # 哦不人
├── MONK.png      # 僧人
├── SHIT.png      # 狗屎人
├── THAN-K.png    # 感恩者
├── MALO.png      # 吗喽
├── ATM-er.png    # 送钱者
├── THIN-K.png    # 思考者
├── SOLO.png      # 孤儿
├── LOVE-R.png    # 多情者
├── WOC!.png      # 握草人
├── IMSB.png      # 自我攻击者
├── IMFW.png      # 废物
└── DRUNK.png     # 酒鬼（隐藏人格）
```