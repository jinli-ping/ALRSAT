# 📋 ALRSAT — AI物流科技企业风险自评工具

<p align="center">
  <b>English</b> | 中文
</p>

> **ALRSAT** is a structured risk self-assessment tool for AI-driven logistics enterprises. Built on COSO (2017), ISO 31000 (2018), and an improved FMEA-C methodology. 5 risk dimensions · 15 assessment items · reverse scoring · radar chart · tiered recommendations.
>
> **Live:** [jinli-ping.github.io/ALRSAT](https://jinli-ping.github.io/ALRSAT/) · **Server:** [jinli.pythonanywhere.com](https://jinli.pythonanywhere.com)
>
> Hubei University of Education · School of Economics and Management | CYDF XH-202626

<p align="center">
  <img src="https://img.shields.io/badge/status-active-success" alt="Status">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="License">
  <img src="https://img.shields.io/badge/Python-3.12-blue" alt="Python">
  <img src="https://img.shields.io/badge/framework-Flask%20%7C%20Chart.js-orange" alt="Framework">
</p>

---

## 🚀 立即体验

| 地址 | 说明 |
|------|------|
| [jinli-ping.github.io/ALRSAT](https://jinli-ping.github.io/ALRSAT/) | ⭐ GitHub Pages（推荐） |
| [jinli.pythonanywhere.com](https://jinli.pythonanywhere.com) | Flask 完整版 |

> 离线使用：下载 `ALRSAT.html`，双击打开即可，无需安装任何东西。

---

## 📸 界面预览

<p align="center">
  <img src="docs/1-assessment.png" width="400" alt="评估量表">
  <img src="docs/2-result.png" width="400" alt="评分结果">
  <img src="docs/3-radar.png" width="400" alt="雷达图">
  <img src="docs/4-suggestions.png" width="400" alt="管控建议">
</p>

---

## 🎯 核心功能

- **5维风险评估**：算法可靠性 / 数据合规 / 物流安全伦理 / 知识产权 / 地缘博弈
- **15题量表**：每题1~5分，含反向题自动反转
- **智能评分**：综合得分 → 🔴高风险(15-39) / 🟡中风险(40-59) / 🟢低风险(60-75)
- **雷达图**：五维保护率一目了然
- **分层建议**：立即行动 → 短期改进 → 长期建设，三阶段管控方案

---

## 🏗 快速开始

```bash
# 方式一：Flask 本地运行
pip install flask
python app.py

# 方式二：纯前端（无需安装）
# 直接双击 ALRSAT.html
```

---

## 📚 理论基础

基于 [COSO (2017)](https://www.coso.org)、[ISO 31000 (2018)](https://www.iso.org/standard/65694.html) 风险管理框架，引入改进 **FMEA-C** 方法（场景复杂度权重），将定性风险评估转化为可量化、可比较的自评工具。

---

## ⭐ 如果觉得有用

给个 Star ⭐ 就是对开源学术工具最好的支持！

---

## 📄 License

MIT © 2026 湖北第二师范学院经济与管理学院
