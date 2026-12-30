#!/usr/bin/env python3
"""
📊 Bootstrap Simulation Dashboard
Track what matters for early-stage agentic startup
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
from pathlib import Path

# Add simulation to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from simulation.world_state import load_state, save_state, reset_state, ResourceType
from simulation.microfis_predictor import MicroFISPredictor
from simulation.agent_simulator import SimulatedAgentEnvironment
from simulation.revenue_simulator import RevenueSimulator


def main():
    st.set_page_config(
        page_title="🍷 Sommelier Bootstrap Sim",
        page_icon="🚀",
        layout="wide"
    )
    
    st.title("🚀 Master Sommelier Bootstrap Simulation")
    st.markdown("*Agentic evolution with $0 budget - measure before you monetize*")
    
    # Initialize simulation components
    if 'sim_initialized' not in st.session_state:
        st.session_state.world = load_state()
        st.session_state.predictor = MicroFISPredictor()
        st.session_state.sim_env = SimulatedAgentEnvironment(
            st.session_state.world, 
            st.session_state.predictor
        )
        st.session_state.sim_initialized = True
    
    world = st.session_state.world
    predictor = st.session_state.predictor
    sim_env = st.session_state.sim_env
    
    # Sidebar controls
    st.sidebar.header("🎛️ Simulation Controls")
    
    # Manual task input
    task_input = st.sidebar.text_area(
        "📝 Test Task",
        placeholder="Describe a task for agents to execute...",
        height=100
    )
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("🚀 Run Task", type="primary"):
            if task_input:
                with st.spinner("Simulating agent execution..."):
                    import asyncio
                    result = asyncio.run(sim_env.run_simulation_step(task_input))
                    st.session_state.last_result = result
                    save_state(world)
                    st.rerun()
    
    with col2:
        if st.button("🔄 Reset Simulation"):
            st.session_state.world = reset_state()
            st.session_state.predictor = MicroFISPredictor()
            st.session_state.sim_env = SimulatedAgentEnvironment(
                st.session_state.world, 
                st.session_state.predictor
            )
            st.rerun()
    
    # Quick test tasks
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🧪 Quick Test Tasks")
    
    test_tasks = [
        "Analyze Python code for security vulnerabilities",
        "Design a scalable microservices architecture",
        "Optimize database query performance",
        "Implement user authentication system",
        "Coordinate multi-agent task distribution"
    ]
    
    for task in test_tasks:
        if st.sidebar.button(f"▶️ {task[:30]}...", key=f"test_{hash(task)}"):
            with st.spinner("Running test task..."):
                import asyncio
                result = asyncio.run(sim_env.run_simulation_step(task))
                st.session_state.last_result = result
                save_state(world)
                st.rerun()
    
    # Main dashboard
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        trust_score = world.resources[ResourceType.TRUST]
        st.metric("🛡️ Trust Score", f"{trust_score:.2f}", 
                 delta=None, delta_color="normal")
        if trust_score > 0.8:
            st.success("✅ High Trust")
        elif trust_score < 0.4:
            st.error("⚠️ Low Trust")
    
    with col2:
        knowledge = world.resources[ResourceType.KNOWLEDGE]
        st.metric("🧠 Knowledge", f"{knowledge:.2f}")
        if knowledge > 0.8:
            st.success("✅ Strong Knowledge")
        elif knowledge < 0.4:
            st.warning("📚 Building Knowledge")
    
    with col3:
        revenue_insights = sim_env.revenue_sim.get_monetization_insights()
        if "total_simulated_value" in revenue_insights:
            value = revenue_insights["total_simulated_value"]
            st.metric("💰 Simulated Value", f"${value:.2f}")
        else:
            st.metric("💰 Simulated Value", "$0.00")
    
    with col4:
        pred_accuracy = predictor.get_prediction_accuracy()
        st.metric("🎯 Prediction Accuracy", f"{pred_accuracy['accuracy']:.1%}")
    
    # World state visualization
    st.subheader("🌍 World State Evolution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Resource levels
        resources = world.get_resource_summary()
        fig = go.Figure(data=[
            go.Bar(
                x=list(resources.keys()),
                y=list(resources.values()),
                marker_color=['#10B981', '#3B82F6', '#F59E0B', '#EF4444']
            )
        ])
        fig.update_layout(
            title="Current Resource Levels",
            yaxis=dict(range=[0, 1]),
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Prediction confidence over time
        if predictor.prediction_history:
            recent_preds = predictor.prediction_history[-20:]
            ticks = [p["tick"] for p in recent_preds]
            confidences = [p["confidence"] for p in recent_preds]
            probabilities = [p["probability"] for p in recent_preds]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ticks, y=probabilities,
                mode='lines+markers',
                name='Success Probability',
                line=dict(color='#3B82F6')
            ))
            fig.add_trace(go.Scatter(
                x=ticks, y=confidences,
                mode='lines+markers',
                name='Confidence',
                line=dict(color='#10B981')
            ))
            fig.update_layout(
                title="Prediction Evolution",
                height=300
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No prediction history yet")
    
    # Recent results
    st.subheader("📊 Recent Simulation Results")
    
    if hasattr(st.session_state, 'last_result'):
        result = st.session_state.last_result
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("### 🎯 Last Task Result")
            st.markdown(f"**Task:** {result.get('prediction', {}).get('prediction_id', 'Unknown')}")
            st.markdown(f"**Predicted Success:** {result.get('prediction', {}).get('success_probability', 0):.1%}")
            st.markdown(f"**Actual Success:** {'✅ Yes' if result.get('actual_success') else '❌ No'}")
            st.markdown(f"**Confidence:** {result.get('prediction', {}).get('confidence', 0):.1%}")
            
            # Key factors
            factors = result.get('prediction', {}).get('key_factors', [])
            if factors:
                st.markdown("**🔍 Key Factors:**")
                for factor in factors:
                    st.markdown(f"• {factor}")
        
        with col2:
            st.markdown("### 💰 Revenue Impact")
            revenue = result.get('revenue_impact', {})
            if 'estimated_value_usd' in revenue:
                st.metric("Value Created", f"${revenue['estimated_value_usd']:.2f}")
            
            signals = revenue.get('value_signals', {})
            if signals:
                st.markdown("**📈 Value Signals:**")
                st.markdown(f"• Time Saved: {signals.get('time_saved_hours', 0):.1f} hrs")
                st.markdown(f"• Decisions: {signals.get('decisions_improved', 0)}")
                st.markdown(f"• Errors Prevented: {signals.get('errors_prevented', 0)}")
    
    # Simulation summary
    st.subheader("📈 Simulation Summary")
    
    summary = sim_env.get_simulation_summary()
    
    if "total_simulations" in summary:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🔢 Total Runs", summary["total_simulations"])
        
        with col2:
            st.metric("✅ Success Rate", f"{summary['recent_success_rate']:.1%}")
        
        with col3:
            st.metric("🎯 Pred Accuracy", f"{summary['prediction_accuracy']:.1%}")
        
        with col4:
            business_health = summary.get("revenue_insights", {}).get("business_model_health", "EARLY")
            st.metric("💼 Business Health", business_health)
    
    # Strategic insights
    st.subheader("🎯 Strategic Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🧠 Predictor Insights")
        pred_insights = predictor.get_insights()
        
        if "feature_importance" in pred_insights:
            st.markdown("**🏆 Feature Importance:**")
            for feature, weight in pred_insights["feature_importance"][:5]:
                st.markdown(f"• {feature}: {weight:.3f}")
        
        if "recent_avg_probability" in pred_insights:
            st.markdown(f"**📊 Avg Success Probability:** {pred_insights['recent_avg_probability']:.1%}")
    
    with col2:
        st.markdown("### 💰 Monetization Insights")
        revenue_insights = sim_env.revenue_sim.get_monetization_insights()
        
        if "business_model_health" in revenue_insights:
            health = revenue_insights["business_model_health"]
            if "EXCELLENT" in health:
                st.success(f"🚀 {health}")
            elif "GOOD" in health:
                st.info(f"📈 {health}")
            else:
                st.warning(f"🔧 {health}")
        
        strategies = sim_env.revenue_sim.suggest_monetization_strategy()
        if strategies:
            st.markdown("**💡 Suggested Strategies:**")
            for strategy in strategies:
                st.markdown(f"• {strategy}")
    
    # Bootstrap guidance
    st.subheader("🚀 Bootstrap Guidance")
    
    # Bootstrap recommendations based on current state
    trust = world.resources[ResourceType.TRUST]
    knowledge = world.resources[ResourceType.KNOWLEDGE]
    
    if trust < 0.4:
        st.warning("⚠️ **Priority: Build Trust** - Focus on reliability and consistency before scaling")
    elif knowledge < 0.4:
        st.info("📚 **Priority: Build Knowledge** - Expand agent capabilities through diverse tasks")
    elif trust > 0.7 and knowledge > 0.7:
        st.success("🚀 **Ready for Growth** - Consider monetization strategies and user acquisition")
    else:
        st.info("🎯 **Continue Learning** - Run more diverse tasks to build capabilities")
    
    # Bootstrap philosophy
    with st.expander("🍷 Bootstrap Philosophy"):
        st.markdown("""
        **Our Bootstrap Principles:**
        
        1. **Robustness Before Revenue** - Build systems that work reliably
        2. **Learning Before Scaling** - Measure actual improvement, not just activity
        3. **Simulation Before Deployment** - Test ideas risk-free in simulation
        4. **Value Before Features** - Focus on what users actually need
        5. **Trust Before Growth** - Earn user trust before seeking expansion
        
        **Current Stage:** Building foundational capabilities through measured learning
        **Next Milestone:** Achieve consistent trust > 0.8 and knowledge > 0.7
        **Monetization Trigger:** Business health moves to "GOOD" or better
        """)


if __name__ == "__main__":
    main()
