import streamlit as st
import math


# --- 1. 核心计算逻辑 ---
def calculate_K_and_R(Q, H, h, S, r, R_init=100.0, tol=1e-5, max_iter=20):
    R_current = R_init
    constant_part = Q / (math.pi * (H ** 2 - h ** 2))

    history = []  # 用于记录每一步迭代，方便在网页上展示

    for i in range(1, max_iter + 1):
        K_new = constant_part * math.log(R_current / r)
        if K_new <= 0:
            return None, None, "计算所得 K <= 0，请检查输入的物理参数是否有误。"

        R_new = 2 * S * math.sqrt(H * K_new)

        # 记录当前步的数据
        history.append({
            "迭代次数": i,
            "代入的 R 值 (m)": round(R_current, 4),
            "计算出的 K 值 (m/d)": round(K_new, 4),
            "更新后的 R 值 (m)": round(R_new, 4)
        })

        if abs(R_new - R_current) < tol:
            return K_new, R_new, history

        R_current = R_new

    return K_new, R_current, history


# --- 2. Streamlit 网页界面设计 ---
st.set_page_config(page_title="潜水井参数迭代计算器", layout="centered")

st.title("🌊 潜水井参数迭代计算器 (K & R)")
st.write("由于渗透系数 $K$ 和影响半径 $R$ 存在循环引用，本工具采用**逐步逼近迭代法**进行求解。")

# 侧边栏或主面板输入参数
st.subheader("📋 输入初始参数")

col1, col2 = st.columns(2)
with col1:
    Q_val = st.number_input("抽水量 Q (m³/d)", value=500.0, step=10.0)
    H_val = st.number_input("潜水层厚度 H (m)", value=15.0, step=1.0)
    h_val = st.number_input("井中水深 h (m)", value=10.0, step=1.0)
with col2:
    S_val = st.number_input("水位下降值 S (m)", value=5.0, step=0.1)
    r_val = st.number_input("井半径 r (m)", value=0.2, step=0.05)
    R_init_val = st.number_input("初始 R 猜想值 (m)", value=100.0, step=10.0)

# 点击按钮开始计算
if st.button("🚀 开始迭代计算", type="primary"):
    # 验证输入合理性
    if H_val <= h_val:
        st.error("❌ 错误：潜水层厚度 H 必须大于井中水深 h！")
    elif r_val <= 0 or Q_val <= 0:
        st.error("❌ 错误：请输入大于 0 的有效物理参数！")
    else:
        # 调用计算
        K_final, R_final, result_history = calculate_K_and_R(
            Q_val, H_val, h_val, S_val, r_val, R_init_val
        )

        if result_history is str:
            st.error(f"❌ {result_history}")
        else:
            # 展示最终结果
            st.success("🎉 计算成功！结果已收敛。")
            res_col1, res_col2 = st.columns(2)
            res_col1.metric(label="渗透系数 K (m/d)", value=f"{K_final:.4f}")
            res_col2.metric(label="影响半径 R (m)", value=f"{R_final:.4f}")

            # 展示迭代过程表格
            st.subheader("📊 迭代收敛过程")
            st.dataframe(result_history, use_container_width=True)
            st.caption("注：观察上表可以发现，无论你初始 R 猜想值填多少，通常只需 3-4 次迭代，K 和 R 就会锁定不动。")