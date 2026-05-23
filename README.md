# 塔防守卫战

一款基于 Pygame 的塔防游戏，支持原版和增强版两种运行模式。

## 运行方式

```bash
# 原版游戏（3种塔、3种敌人、5波）
python main.py

# 增强版游戏（6种塔、6种敌人、12波 + 更多功能）
python run.py
```

## 环境依赖

- Python 3.9+
- Pygame 2.6.1

```bash
pip install pygame==2.6.1
```

---

## 游戏内容

### 防御塔

| 塔 | 费用 | 射程 | 伤害 | 冷却 | 特性 |
|----|------|------|------|------|------|
| 箭塔 | 60 | 150 | 24 | 0.72s | 稳定输出，新手友好 |
| 冰塔 | 90 | 135 | 11 | 1.05s | 减速敌人 45%，持续 1.8s |
| 火塔 | 115 | 118 | 9 | 0.28s | 高频攻击，灼烧 DPS 14，持续 1.6s |
| 狙击塔 | 170 | 255 | 120 | 2.4s | 穿甲 999，斩杀血量低于 16% 的敌人，优先攻击血量最高的目标 |
| 电塔 | 145 | 135 | 20 | 0.85s | 连锁闪电跳跃 4 次（半径 90），每次伤害衰减 38%，附带减速 |
| 毒塔 | 105 | 145 | 4 | 0.65s | 中毒 DPS 13 持续 4s，附带减速，优先攻击未中毒的敌人 |

### 敌人

| 敌人 | 血量 | 速度 | 奖励 | 漏怪 | 特性 |
|------|------|------|------|------|------|
| 普通 | 95 | 56 | 14 | 1 | 基础敌人 |
| 快速 | 62 | 94 | 16 | 1 | 速度快，血量低 |
| BOSS | 460 | 34 | 75 | 3 | 高血量，移动慢 |
| 坦克 | 900 | 26 | 120 | 5 | 护甲 14，减速抗性 55%，需要集中火力击杀 |
| 治疗者 | 150 | 46 | 30 | 2 | 每 1.2s 治疗半径 95 内的友军 22 点血量，需优先击杀 |
| 蜂群 | 34 | 118 | 8 | 1 | 闪避率 28%，极快成群出现，适合范围攻击塔应对 |

### 波次配置（12波）

| 波次 | 敌人组成 |
|------|---------|
| 1 | 8 普通 |
| 2 | 10 普通 + 5 快速 |
| 3 | 10 快速 + 8 普通 |
| 4 | 1 BOSS + 12 普通 + 8 快速 |
| 5 | 2 BOSS + 14 快速 + 10 普通 |
| 6 | 20 蜂群 + 8 快速 |
| 7 | 3 坦克 + 15 普通 + 2 治疗 |
| 8 | 2 BOSS + 2 坦克 + 12 快速 + 3 治疗 |
| 9 | 25 蜂群 + 4 坦克 + 4 治疗 |
| 10 | 3 BOSS + 5 坦克 + 15 快速 + 5 治疗 + 10 蜂群 |
| 11 | 8 坦克 + 4 BOSS + 6 治疗 + 20 蜂群 |
| 12 | 5 BOSS + 6 坦克 + 20 快速 + 8 治疗 |

---

## 操作说明

### 基础操作

| 按键 | 功能 |
|------|------|
| 1-9 | 选择对应防御塔 |
| 鼠标左键 | 点击空地建造防御塔 / 点击卡片选择塔 |
| 空格 | 提前开启下一波 |
| ESC | 返回主菜单 / 退出游戏 |
| R | 游戏结束后重新开始 |

### 增强版新增操作

| 按键 | 功能 |
|------|------|
| P | 暂停 / 继续游戏 |
| U | 升级选中的塔（最高 3 级） |
| 鼠标右键 | 出售防御塔（返还 60% 金币） |

---

## 增强版功能

### 塔升级系统

- 点击已建造的塔选中它，按 **U** 键升级
- 最高 3 级，每级伤害 +40%，范围 +10%
- 升级费用 = 基础费用 × 等级 × 0.75
- 塔下方显示金色星星表示等级

### 塔出售系统

- 右键点击已建造的塔出售
- 返还 60% 的总投入金币

### 暂停系统

- 按 **P** 键暂停游戏
- 暂停时游戏逻辑冻结，显示半透明遮罩

### 粒子特效

- 建塔时：塔位置爆发金色 + 蓝色粒子
- 敌人死亡：金色粒子 + 金币奖励
- 敌人到达大门：红色粒子警告

### 成就系统

| 成就 | 条件 |
|------|------|
| 初战告捷 | 击杀第一个敌人 |
| 波次大师 | 完成所有波次 |
| 塔防收藏家 | 在一局中建造所有类型的塔 |
| 经济大师 | 通关时剩余金币超过 500 |
| 速通达人 | 在 3 分钟内通关 |
| 全面升级 | 将一座塔升到满级 |
| 屠龙勇士 | 击杀 10 个 BOSS 敌人 |
| 滴水不漏 | 不损失任何生命通关 |

### 增强 HUD

- FPS 显示（需在设置中开启）
- 下一波预告

---

## 项目结构

```
tower_game/
├── main.py                  # 原版游戏主程序（不可修改）
├── run.py                   # 增强版入口
├── requirements.txt         # 依赖：pygame==2.6.1
│
├── config/
│   ├── __init__.py
│   ├── game_data.py         # 新塔/敌人/波次数据定义
│   └── settings.py          # 用户设置管理
│
├── extensions/
│   ├── __init__.py          # 补丁工具函数 + 扩展注册
│   ├── pause_system.py      # 暂停功能
│   ├── tower_upgrade.py     # 塔升级系统
│   ├── tower_sell.py        # 塔出售系统
│   ├── particle_effects.py  # 粒子特效
│   ├── achievement.py       # 成就系统
│   └── enhanced_hud.py      # 增强 HUD
│
├── data/
│   ├── default_settings.json  # 默认设置
│   └── achievements.json      # 成就定义
│
├── icon/                    # 图片资源
│   ├── background.jpg       # 游戏背景
│   ├── menu_background.jpg  # 菜单背景
│   ├── normal_tower.png     # 箭塔
│   ├── freeze_tower.png     # 冰塔
│   ├── flame_tower.png      # 火塔
│   ├── sniper_tower.png     # 狙击塔（自动生成占位图）
│   ├── tesla_tower.png      # 电塔（自动生成占位图）
│   ├── poison_tower.png     # 毒塔（自动生成占位图）
│   ├── normal_enemy.png     # 普通敌人
│   ├── fast_enemy.png       # 快速敌人
│   ├── boss_enemy.png       # BOSS
│   ├── tank_enemy.png       # 坦克（自动生成占位图）
│   ├── healer_enemy.png     # 治疗者（自动生成占位图）
│   └── swarm_enemy.png      # 蜂群（自动生成占位图）
│
└── sound/                   # 音效资源
    ├── main_menu.ogg        # 菜单音乐
    ├── ingame.ogg           # 游戏中音乐
    ├── shoot.ogg            # 射击音效
    ├── win.ogg              # 胜利音效
    └── game_over.wav        # 失败音效
```

---

## 技术架构

### 核心策略：猴子补丁

增强版采用**新入口 + 猴子补丁**策略，在不修改 `main.py` 的基础上扩展功能：

1. `run.py` 导入 `main` 模块
2. 在游戏启动前，通过补丁注入新数据和功能
3. `main.py` 保持原样，`python main.py` 仍可运行原版

### 扩展机制

```python
# extensions/__init__.py
def patch_method(obj, method_name, wrapper_fn):
    """替换实例方法，wrapper_fn 可调用 original 执行原逻辑"""
    original = getattr(obj, method_name)
    def patched(self, *args, **kwargs):
        def call_original(*a, **kw):
            return original(*a, **kw)
        return wrapper_fn(self, call_original, *args, **kwargs)
    setattr(obj, method_name, types.MethodType(patched, obj))
```

每个扩展模块通过 `install(game, settings)` 函数注册补丁，按顺序链式调用。

---

## 自定义配置

### 修改游戏数据

编辑 `config/game_data.py` 可调整：
- 塔属性（费用、伤害、射程、冷却）
- 敌人属性（血量、速度、奖励）
- 波次组成

### 修改设置

编辑 `data/default_settings.json`：

```json
{
  "master_volume": 0.8,
  "music_volume": 0.6,
  "sfx_volume": 1.0,
  "difficulty": "normal",
  "show_fps": false,
  "particle_effects": true
}
```

---

## 替换素材

占位图片会自动生成在 `icon/` 目录下。替换时保持文件名一致即可：

| 文件 | 建议尺寸 | 说明 |
|------|---------|------|
| `sniper_tower.png` | 54x54 | 狙击塔图片 |
| `tesla_tower.png` | 54x54 | 电塔图片 |
| `poison_tower.png` | 54x54 | 毒塔图片 |
| `tank_enemy.png` | 60x60 | 坦克敌人图片 |
| `healer_enemy.png` | 42x42 | 治疗者敌人图片 |
| `swarm_enemy.png` | 28x28 | 蜂群敌人图片 |

---

## 开发说明

### 添加新扩展

1. 在 `extensions/` 下创建新文件
2. 实现 `install(game, settings)` 函数
3. 使用 `patch_method` 注册补丁
4. 在 `extensions/__init__.py` 的 `install_all` 中添加导入

```python
# extensions/my_extension.py
from . import patch_method

def install(game, settings):
    def enhanced_update(self, original, dt):
        original(dt)  # 调用原逻辑
        # 新增逻辑...
    
    patch_method(game, 'update', enhanced_update)
```

### 添加新塔/敌人

1. 在 `config/game_data.py` 中添加数据定义
2. 准备对应图片放入 `icon/` 目录（或使用占位图）
3. 在波次配置中添加新敌人

---

## 许可证

本项目仅供学习使用。
