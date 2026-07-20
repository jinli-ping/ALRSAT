"""
ALRSAT - AI物流企业风险自评工具
=================================
基于 COSO (2017)、ISO 31000 (2018) 和改进 FMEA-C 方法论
直接运行: python app.py
浏览器打开: http://localhost:5000
"""
from flask import Flask, render_template_string, request, jsonify
import json

app = Flask(__name__)

# ============================================================
#  ALRSAT 量表配置 — 15道题，五维度，每维3题
# ============================================================

QUESTIONS = [
    # 维度一：算法可靠性
    {"id": "Q1", "dim": "算法可靠性", "text": "企业已制定并执行算法模型上线前的独立测试验证规程（含极端场景压力测试），且每次算法迭代均有完整的测试记录存档。", "reverse": False},
    {"id": "Q2", "dim": "算法可靠性", "text": "企业建立了模型性能持续监控机制，能够实时检测模型漂移，并在性能下降超过预设阈值时自动触发人工复核与再训练流程。", "reverse": False},
    {"id": "Q3", "dim": "算法可靠性", "text": "企业的无人配送/仓储设备在遇到系统故障或超出设计场景的情况时，缺乏自动降级或安全停运的应急处理标准与操作规程。", "reverse": True},

    # 维度二：数据合规
    {"id": "Q4", "dim": "数据合规", "text": "企业在采集客户、员工或第三方个人信息前，均已履行告知同意程序，并将采集范围严格限制在业务所必需的最小范围内，有规范的知情同意文本。", "reverse": False},
    {"id": "Q5", "dim": "数据合规", "text": "企业已建立数据分类分级管理制度，对个人信息、商业机密等敏感数据实施加密存储，并定期开展数据安全审计，有完整记录可供查验。", "reverse": False},
    {"id": "Q6", "dim": "数据合规", "text": "企业存在将用户数据传输至境外服务器的业务场景，但尚未完成《数据出境安全评估办法》要求的数据出境安全评估，也未签署标准合同或通过认证。", "reverse": True},

    # 维度三：物流安全伦理
    {"id": "Q7", "dim": "物流安全伦理", "text": "企业已制定无人配送/仓储设备运营事故应急预案，明确界定事故发生时企业、保险方、场地方等各方的责任边界与赔偿机制，并定期开展应急演练。", "reverse": False},
    {"id": "Q8", "dim": "物流安全伦理", "text": "企业已对AI配送路径规划算法进行公平性审查，确认算法不存在针对特定地区、群体的配送服务歧视，并形成审查报告存档。", "reverse": False},
    {"id": "Q9", "dim": "物流安全伦理", "text": "企业当前运营的无人配送或仓储机器人设备，尚未投保覆盖人身伤害及第三方财产损失的专项责任保险，或现有保险不覆盖AI设备特有的责任场景。", "reverse": True},

    # 维度四：知识产权保护
    {"id": "Q10", "dim": "知识产权保护", "text": "企业核心算法已申请专利保护或完成商业秘密登记，同时制定了关键技术人员的保密协议和离职竞业限制制度，有效防范技术外泄风险。", "reverse": False},
    {"id": "Q11", "dim": "知识产权保护", "text": "企业已完成全量开源代码的合规审查，确认所使用的开源组件许可证（如GPL、Apache等）与商业化产品兼容，且未侵犯第三方知识产权。", "reverse": False},
    {"id": "Q12", "dim": "知识产权保护", "text": "企业在构建AI训练数据集时，尚未对数据来源的合规性进行系统性审查，存在数据权属不清晰、使用授权不完整或可能侵犯他人著作权的情况。", "reverse": True},

    # 维度五：地缘博弈应对
    {"id": "Q13", "dim": "地缘博弈应对", "text": "企业已针对所有出海业务所在国的数据本地化法规要求完成合规评估，制定了数据本地化存储方案，并在技术架构上具备快速切换数据存储地点的能力。", "reverse": False},
    {"id": "Q14", "dim": "地缘博弈应对", "text": "企业已对核心技术产品是否受我国及业务目标市场国的出口管制法规约束进行法律评估，并建立了出口管制合规审查流程，经过认证的技术人员负责执行。", "reverse": False},
    {"id": "Q15", "dim": "地缘博弈应对", "text": "企业缺乏系统性的地缘政治风险监测机制，未定期评估国际关系变化对企业海外业务的影响，也未制定业务中断应急预案或供应链替代方案。", "reverse": True},
]

DIMS = ["算法可靠性", "数据合规", "物流安全伦理", "知识产权保护", "地缘博弈应对"]

RECOMMENDATIONS = {
    "低风险": {
        "level": "🟢 低风险",
        "score_range": "60~75分",
        "summary": "风险管理体系完善，各维度保护率≥80%，维持并持续优化。",
        "立即行动": [
            "召开风险管理年度评审会议，确认各维度评估结果与实际运营状况一致",
            "识别保护率最高的维度，总结成功经验形成可复制的最佳实践文档"
        ],
        "短期改进": [
            "针对保护率80%~90%的维度进行精细化提升",
            "引入外部审计或同行对标，验证自评结果的客观性",
            "建立风险管理仪表盘，实现各维度指标实时监控"
        ],
        "长期建设": [
            "前瞻性布局新兴风险的管控措施",
            "将风险管理最佳实践向供应链上下游推广",
            "将风险管理理念融入企业文化，从制度驱动升级为文化驱动"
        ],
        "复评周期": "每6个月"
    },
    "中风险": {
        "level": "🟡 中风险",
        "score_range": "40~59分",
        "summary": "存在1~3个明显短板维度（保护率53%~80%），需针对性改进。",
        "立即行动": [
            "根据雷达图识别保护率最低的1~2个维度作为优先改进对象",
            "对照量表题目逐项分析失分原因，形成失分诊断清单",
            "指定各维度改进责任人，设定改进目标值"
        ],
        "短期改进": [
            "算法可靠性：建立算法上线前独立验证流程，制定极端场景测试清单",
            "数据合规：全面盘点数据采集场景，补充知情同意流程",
            "物流安全伦理：制定无人设备事故应急预案，购买专项责任保险",
            "知识产权：启动核心算法专利申请，完成开源代码合规审查",
            "地缘博弈：完成目标市场数据本地化法规调研"
        ],
        "长期建设": [
            "建立定期风险评估制度，每3个月使用ALRSAT复评",
            "将ALRSAT评估结果纳入管理层绩效考核指标",
            "逐步建立风险管理知识库"
        ],
        "复评周期": "每3个月"
    },
    "高风险": {
        "level": "🔴 高风险",
        "score_range": "15~39分",
        "summary": "多维度保护率低于53%，存在系统性风险管理缺陷，需紧急整改。",
        "立即行动": [
            "⚠️ 暂停风险最高维度的业务拓展，优先修复根本缺陷",
            "24小时内成立风险专项工作组，由CEO直接负责",
            "向董事会和投资人通报风险状况和整改计划"
        ],
        "短期改进": [
            "一周内聘请外部专家完成风险敞口紧急评估",
            "制定详细整改方案（含具体措施、时间节点、责任人、验收标准）",
            "启动全员风险意识培训"
        ],
        "长期建设": [
            "一个月内完成核心整改措施落地，提交整改报告",
            "使用ALRSAT复评，确保得分提升至中风险区间",
            "每月向董事会汇报整改进度直至稳定在中风险以上"
        ],
        "复评周期": "每月（直至升至中风险）"
    }
}


def calculate(answers):
    """Calculate scores from answers dict {Q1: 3, Q2: 4, ...}"""
    dim_scores = {d: 0 for d in DIMS}
    raw_dim = {d: 0 for d in DIMS}

    for q in QUESTIONS:
        raw = int(answers.get(q["id"], 3))
        if q["reverse"]:
            raw = 6 - raw  # reverse scoring
        dim_scores[q["dim"]] += raw
        raw_dim[q["dim"]] += raw

    total = sum(dim_scores.values())

    if total >= 60:
        level = "低风险"
    elif total >= 40:
        level = "中风险"
    else:
        level = "高风险"

    # Calculate protection rates
    protection = {d: round(dim_scores[d] / 15 * 100, 1) for d in DIMS}

    return {
        "dim_scores": dim_scores,
        "total": total,
        "level": level,
        "protection": protection,
        "recommendations": RECOMMENDATIONS[level]
    }


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, questions_json=json.dumps(QUESTIONS, ensure_ascii=False))


@app.route('/calculate', methods=['POST'])
def calc():
    answers = request.json
    result = calculate(answers)
    return jsonify(result)


# ============================================================
#  HTML 模板 — 完整前端界面
# ============================================================

HTML_TEMPLATE = r'''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ALRSAT — AI物流企业风险自评工具</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
* { margin:0; padding:0; box-sizing:border-box; }
body { font-family:"Microsoft YaHei","PingFang SC",sans-serif; background:#f0f2f5; color:#333; line-height:1.8; }
.container { max-width:900px; margin:0 auto; padding:20px; }
.header { background:linear-gradient(135deg,#1a237e,#283593); color:#fff; padding:40px 30px; border-radius:12px; margin-bottom:30px; text-align:center; }
.header h1 { font-size:28px; margin-bottom:8px; }
.header p { opacity:0.85; font-size:14px; }
.section { background:#fff; border-radius:10px; padding:30px; margin-bottom:20px; box-shadow:0 2px 8px rgba(0,0,0,0.06); }
.section h2 { font-size:18px; color:#1a237e; border-left:4px solid #1a237e; padding-left:12px; margin-bottom:20px; }
.question { margin-bottom:18px; padding:12px 16px; background:#fafafa; border-radius:8px; border-left:3px solid #e0e0e0; }
.question .q-id { font-weight:bold; color:#555; font-size:13px; }
.question .q-text { margin:6px 0; font-size:15px; }
.question .reverse-badge { color:#e53935; font-size:12px; font-weight:bold; }
.score-row { display:flex; gap:12px; margin-top:8px; align-items:center; }
.score-btn { width:38px; height:38px; border:2px solid #ccc; border-radius:50%; background:#fff; cursor:pointer; font-size:14px; transition:all 0.2s; display:flex; align-items:center; justify-content:center; }
.score-btn:hover { border-color:#1a237e; background:#e8eaf6; }
.score-btn.selected { background:#1a237e; color:#fff; border-color:#1a237e; font-weight:bold; }
.score-labels { display:flex; justify-content:space-between; font-size:11px; color:#999; margin-top:4px; padding:0 5px; }
.submit-btn { display:block; width:100%; padding:16px; background:linear-gradient(135deg,#1a237e,#3949ab); color:#fff; border:none; border-radius:10px; font-size:18px; cursor:pointer; margin-top:20px; transition:all 0.3s; }
.submit-btn:hover { transform:translateY(-2px); box-shadow:0 6px 20px rgba(26,35,126,0.3); }
.submit-btn:disabled { background:#ccc; cursor:not-allowed; transform:none; }

/* Results */
.result-hidden { display:none; }
.result-visible { display:block; }
.result-header { text-align:center; margin-bottom:30px; }
.result-level { font-size:36px; font-weight:bold; margin:10px 0; }
.result-total { font-size:20px; color:#666; }
.chart-container { max-width:500px; margin:20px auto; }
.dim-scores { display:grid; grid-template-columns:repeat(5,1fr); gap:10px; margin:20px 0; }
.dim-card { text-align:center; padding:15px 8px; background:#f5f5f5; border-radius:8px; }
.dim-card .dim-name { font-size:12px; color:#777; margin-bottom:4px; }
.dim-card .dim-value { font-size:24px; font-weight:bold; color:#1a237e; }
.dim-card .dim-pct { font-size:12px; color:#888; }
.rec-list { list-style:none; padding:0; }
.rec-list li { padding:8px 12px; margin:4px 0; background:#fafafa; border-radius:6px; font-size:14px; }
.rec-list li::before { content:"▸ "; color:#1a237e; }
.rec-section { margin:15px 0; }
.rec-section h3 { font-size:16px; color:#1a237e; margin-bottom:8px; }
@media (max-width:600px) {
    .dim-scores { grid-template-columns:repeat(2,1fr); }
    .score-btn { width:32px; height:32px; font-size:12px; }
}
</style>
</head>
<body>
<div class="container">

    <div class="header">
        <h1>📋 ALRSAT</h1>
        <p>AI物流科技企业风险自评工具<br>AI-Logistics Risk Self-Assessment Tool<br>湖北第二师范学院 · 经济与管理学院</p>
    </div>

    <!-- Assessment Form -->
    <div id="assessment-form">
        <div class="section">
            <h2>使用说明</h2>
            <p style="color:#666;font-size:14px;">
            请根据企业实际情况，对以下15个题目进行<strong>1~5分</strong>打分<br>
            <strong>1分</strong> = 完全不符合　<strong>5分</strong> = 完全符合<br>
            ⚠️ 标注 <span style="color:#e53935;">★反向</span> 的题目得分将自动反转（实际得分 = 6 - 填写分）
            </p>
        </div>
    </div>

    <!-- Questions rendered by JS -->
    <div id="questions-container"></div>

    <button class="submit-btn" onclick="calculate()" id="submit-btn">📊 提交评估</button>

    <!-- Results -->
    <div id="results" class="result-hidden">
        <div class="section result-header">
            <div style="font-size:14px;color:#888;">综合得分</div>
            <div style="font-size:48px;font-weight:bold;color:#1a237e;" id="result-total"></div>
            <div class="result-level" id="result-level"></div>
            <div id="result-summary" style="color:#666;"></div>
        </div>

        <div class="section">
            <h2>五维度保护率</h2>
            <div class="dim-scores" id="dim-scores"></div>
            <div class="chart-container">
                <canvas id="radarChart"></canvas>
            </div>
        </div>

        <div class="section" id="recommendations-section"></div>

        <button class="submit-btn" onclick="resetForm()" style="background:linear-gradient(135deg,#43a047,#66bb6a);">🔄 重新评估</button>
    </div>

</div>

<script>
// ============================================================
//  ALRSAT 量表配置
// ============================================================

const DIMS = ["算法可靠性","数据合规","物流安全伦理","知识产权保护","地缘博弈应对"];

const QUESTIONS = {{ questions_json | safe }};

// ============================================================
//  Render assessment form
// ============================================================

let currentDim = "";

function renderQuestions() {
    const container = document.getElementById("questions-container");
    const byDim = {};
    QUESTIONS.forEach(q => {
        if (!byDim[q.dim]) byDim[q.dim] = [];
        byDim[q.dim].push(q);
    });

    let dimIdx = 0;
    for (const dim of DIMS) {
        const qs = byDim[dim] || [];
        const section = document.createElement("div");
        section.className = "section";
        section.innerHTML = `<h2>▎维度${dimIdx+1}：${dim}（Q${qs[0]?.id}~Q${qs[qs.length-1]?.id}）</h2>`;

        qs.forEach(q => {
            const div = document.createElement("div");
            div.className = "question";
            div.innerHTML = `
                <div class="q-id">${q.id} ${q.reverse ? '<span class="reverse-badge">★反向</span>' : ''}</div>
                <div class="q-text">${q.text}</div>
                <div class="score-row">
                    ${[1,2,3,4,5].map(n =>
                        `<button class="score-btn" onclick="selectScore('${q.id}',${n},this)" data-q="${q.id}" data-v="${n}">${n}</button>`
                    ).join("")}
                </div>
                <div class="score-labels">
                    <span>1=完全不符合</span><span>5=完全符合</span>
                </div>
            `;
            section.appendChild(div);
        });

        container.appendChild(section);
        dimIdx++;
    }
}

function selectScore(qid, value, btn) {
    // Deselect all buttons for this question
    document.querySelectorAll(`[data-q="${qid}"]`).forEach(b => b.classList.remove("selected"));
    // Select the clicked one
    btn.classList.add("selected");
    // Store answer
    if (!window._answers) window._answers = {};
    window._answers[qid] = value;

    // Check if all questions answered
    const total = Object.keys(window._answers).length;
    document.getElementById("submit-btn").disabled = total < 15;
    document.getElementById("submit-btn").textContent = total < 15
        ? `📊 提交评估（已填 ${total}/15）`
        : "📊 提交评估";
}

async function calculate() {
    if (!window._answers || Object.keys(window._answers).length < 15) {
        alert("请完成全部15道题后再提交");
        return;
    }

    const resp = await fetch("/calculate", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(window._answers)
    });
    const result = await resp.json();

    // Show results
    document.getElementById("assessment-form").style.display = "none";
    document.getElementById("questions-container").style.display = "none";
    document.getElementById("submit-btn").style.display = "none";
    document.getElementById("results").className = "result-visible";

    // Total score
    document.getElementById("result-total").textContent = result.total + " 分";
    document.getElementById("result-level").textContent = result.recommendations.level;
    document.getElementById("result-summary").textContent = result.recommendations.summary;

    // Dimension scores
    const dimDiv = document.getElementById("dim-scores");
    dimDiv.innerHTML = DIMS.map(d => `
        <div class="dim-card">
            <div class="dim-name">${d.substring(0,4)}</div>
            <div class="dim-value">${result.dim_scores[d]}/15</div>
            <div class="dim-pct">${result.protection[d]}%</div>
        </div>
    `).join("");

    // Radar chart
    drawRadar(result.protection);

    // Recommendations
    const rec = result.recommendations;
    document.getElementById("recommendations-section").innerHTML = `
        <h2>分层管控建议 — ${rec.level}</h2>
        <p style="color:#666;margin-bottom:15px;">复评周期：${rec["复评周期"]}</p>
        <div class="rec-section"><h3>🔴 立即行动</h3>
            <ul class="rec-list">${rec["立即行动"].map(r => `<li>${r}</li>`).join("")}</ul>
        </div>
        <div class="rec-section"><h3>🟡 短期改进（1~3个月）</h3>
            <ul class="rec-list">${rec["短期改进"].map(r => `<li>${r}</li>`).join("")}</ul>
        </div>
        <div class="rec-section"><h3>🟢 长期建设（3~12个月）</h3>
            <ul class="rec-list">${rec["长期建设"].map(r => `<li>${r}</li>`).join("")}</ul>
        </div>
    `;

    // Scroll to results
    document.getElementById("results").scrollIntoView({behavior:"smooth"});
}

let radarChart = null;
function drawRadar(protection) {
    const ctx = document.getElementById("radarChart").getContext("2d");
    if (radarChart) radarChart.destroy();

    const values = DIMS.map(d => protection[d]);

    radarChart = new Chart(ctx, {
        type: "radar",
        data: {
            labels: DIMS,
            datasets: [{
                label: "保护率 (%)",
                data: values,
                backgroundColor: "rgba(26,35,126,0.2)",
                borderColor: "#1a237e",
                borderWidth: 2,
                pointBackgroundColor: "#1a237e",
            }, {
                label: "60% 中低风险临界线",
                data: [60,60,60,60,60],
                borderColor: "rgba(255,152,0,0.5)",
                borderDash: [5,5],
                borderWidth: 1.5,
                pointRadius: 0,
                fill: false,
            }, {
                label: "80% 低风险线",
                data: [80,80,80,80,80],
                borderColor: "rgba(76,175,80,0.5)",
                borderDash: [5,5],
                borderWidth: 1.5,
                pointRadius: 0,
                fill: false,
            }]
        },
        options: {
            responsive: true,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { stepSize: 20 }
                }
            },
            plugins: {
                title: {
                    display: true,
                    text: "AI物流企业风险自评雷达图",
                    font: { size: 16 }
                }
            }
        }
    });
}

function resetForm() {
    window._answers = {};
    document.getElementById("assessment-form").style.display = "";
    document.getElementById("questions-container").style.display = "";
    document.getElementById("submit-btn").style.display = "";
    document.getElementById("results").className = "result-hidden";
    document.getElementById("submit-btn").disabled = true;
    document.getElementById("submit-btn").textContent = "📊 提交评估";
    document.querySelectorAll(".score-btn").forEach(b => b.classList.remove("selected"));
    window.scrollTo({top:0, behavior:"smooth"});
}

// Init
renderQuestions();
document.getElementById("submit-btn").disabled = true;
</script>
</body>
</html>
'''


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("  ALRSAT — AI物流企业风险自评工具")
    print("  浏览器打开: http://localhost:5000")
    print("=" * 60 + "\n")
    app.run(host='127.0.0.1', port=5000, debug=False)
