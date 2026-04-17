'use client'

import SceneHeader from '@/components/sections/SceneHeader'

interface EntItem {
  image: string
  emoji: string
  title: string
  desc: string
  tags?: string[]
}

const AIRPORT_ENT: EntItem[] = [
  { image: '/images/doh/discover.jpg', emoji: '🌳', title: '热带花园 The Orchard', desc: '6000 平米室内热带花园，300+ 棵树、25000 棵植物，1.2 公里数字灯带。所有转机旅客免费进入。航站楼中心位置。' },
  { image: '/images/doh/lounges.jpg', emoji: '🛋', title: 'Al Mourjan 贵宾室', desc: '卡航商务舱 / 头等舱旅客免费。阿拉伯风格内饰，自助餐 + 单点菜单，家庭区带儿童游戏室。' },
  { image: '/images/doh/shop.jpg', emoji: '🛍', title: '免税购物区', desc: '65+ 家品牌店铺，24 小时营业。The Orchard 周围集中。' },
  { image: '/images/doh/dine.jpg', emoji: '🍽', title: '餐饮美食', desc: '60+ 家餐厅。推荐 Basta（卡塔尔菜）、Comptoir Libanais（黎巴嫩菜）、Evergreen Organics（素食）。美食广场含亚洲菜。' },
  { image: '/images/doh/relax.jpg', emoji: '😴', title: '休息 / 睡眠', desc: "免费休息区 L 型躺椅。付费 Sleep 'n Fly 胶囊舱。Oryx 机场酒店可按小时入住（含泳池健身房）。" },
]

const LOCAL_ATTRACTIONS: EntItem[] = [
  {
    image: '/images/doha-attractions/souq-waqif.jpg',
    emoji: '🏛',
    title: '瓦其夫集市',
    desc: '百年传统市场，2006 年修缮。鹅卵石小巷有香料店、黄金首饰、手工艺品、猎鹰市场。夜晚灯光最佳。',
    tags: ['🕐 全天（周五下午 4 点后）', '🎟 免费', '⏱ 2-3 小时', '💡 带现金可砍价'],
  },
  {
    image: '/images/doha-attractions/mia.jpg',
    emoji: '🎨',
    title: '伊斯兰艺术博物馆',
    desc: '贝聿铭设计，人工岛上。18 展厅，7-20 世纪伊斯兰艺术 1400+ 件。顶层 IDAM 餐厅俯瞰多哈湾。',
    tags: ['🕐 周六-二 9-19 / 周四 9-21', '🎟 50 里亚尔', '⏱ 2-3 小时', '💡 着装需遮肩膝'],
  },
  {
    image: '/images/doha-attractions/pearl-qatar.jpg',
    emoji: '💎',
    title: '珍珠岛 The Pearl',
    desc: '人工岛奢华购物区。威尼斯风运河区色彩斑斓，游艇码头。350+ 品牌、130+ 店铺、各国餐厅。',
    tags: ['🕐 全天', '🎟 免费', '⏱ 2-4 小时', '💡 适合拍照 + 购物'],
  },
  {
    image: '/images/doha-attractions/corniche.jpg',
    emoji: '🌅',
    title: '滨海大道 Corniche',
    desc: '7 公里海滨步道，多哈天际线全景。专用跑步骑行道。可乘传统帆船夜游。',
    tags: ['🕐 全天', '🎟 免费', '⏱ 1-2 小时', '💡 日落前去最美'],
  },
]

interface EntertainmentSectionProps {
  hideLocalAttractions?: boolean
}

export default function EntertainmentSection({ hideLocalAttractions = false }: EntertainmentSectionProps) {
  return (
    <>
      {/* Airport entertainment */}
      <section className="scene scene--alt" id="airport-ent">
        <div className="scene__inner">
          <SceneHeader
            sceneNumber="SCENE 06"
            title="机场娱乐休闲"
            subtitle="转机间隙逛一逛"
          />
          <div className="ent-grid">
            {AIRPORT_ENT.map((item, i) => (
              <div className="ent-card cin-reveal cin-reveal--in" key={i}>
                <div className="ent-card__img" style={{ backgroundImage: `url('${item.image}')` }}>
                  <div className="ent-card__img-grad" />
                  <div className="ent-card__img-name">{item.emoji} {item.title}</div>
                </div>
                <div className="ent-card__body">
                  <p className="ent-card__desc">{item.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Local attractions — hidden in delay mode */}
      {!hideLocalAttractions && (
        <section className="scene" id="local-ent">
          <div className="scene__inner">
            <SceneHeader
              sceneNumber="SCENE 07"
              title="当地娱乐休闲（需出境）"
              subtitle="96 小时免签，时间充裕可以出去逛逛"
            />
            <div className="ent-grid">
              {LOCAL_ATTRACTIONS.map((item, i) => (
                <div className="ent-card cin-reveal cin-reveal--in" key={i}>
                  <div className="ent-card__img" style={{ backgroundImage: `url('${item.image}')` }}>
                    <div className="ent-card__img-grad" />
                    <div className="ent-card__img-name">{item.emoji} {item.title}</div>
                  </div>
                  <div className="ent-card__body">
                    <p className="ent-card__desc">{item.desc}</p>
                    {item.tags && (
                      <div className="ent-card__tags">
                        {item.tags.map((tag, j) => (
                          <span className="ent-card__tag" key={j}>{tag}</span>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}
    </>
  )
}
