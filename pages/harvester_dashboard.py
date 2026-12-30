import json
import sys
from pathlib import Path

import streamlit as st

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from harvester_file_system import HarvesterFileIntelligence

# Page configuration
st.set_page_config(
    page_title="Harvester Dashboard - AI Banking Supervisor",
    page_icon="🌾",
    layout="wide",
)

# Header
st.title("🌾 Harvester Intelligence Dashboard")
st.markdown("Hash-based document intelligence and pattern recognition")

# Initialize harvester
harvester = HarvesterFileIntelligence(Path("."))

# Sidebar statistics
st.sidebar.header("📊 Harvest Statistics")
stats = harvester.get_harvest_statistics()

st.sidebar.metric("Total Harvested", stats["total_harvested"])
st.sidebar.metric("Pattern Types", len(stats["patterns_detected"]))

if stats["top_patterns"]:
    st.sidebar.subheader("🔥 Top Patterns")
    for pattern, count in stats["top_patterns"][:5]:
        st.sidebar.write(f"**{pattern}**: {count}")

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.header("🧠 Intelligent Files")

    # Get high intelligence files
    intelligent_files = harvester.get_intelligent_files(min_score=0.5)

    if intelligent_files:
        for file_record in intelligent_files[:10]:
            with st.expander(
                f"📄 {file_record['file_name']} ({file_record['intelligence_score']:.1%})"
            ):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write(f"**Hash:** `{file_record['file_hash'][:16]}...`")
                    st.write(f"**Size:** {file_record['file_size'] / 1024:.1f} KB")
                    st.write(f"**Type:** {file_record['mime_type']}")
                with col_b:
                    st.write(
                        f"**Intelligence:** {file_record['intelligence_score']:.1%}"
                    )
                    st.write(f"**Method:** {file_record['harvest_method']}")

                # Tags
                if file_record["metadata_tags"]:
                    st.write("**Tags:**")
                    tags_html = " ".join(
                        [
                            f'<span style="background-color: #e0e7ff; color: #3730a3; padding: 2px 6px; border-radius: 8px; margin: 1px;">#{tag}</span>'
                            for tag in file_record["metadata_tags"]
                        ]
                    )
                    st.markdown(tags_html, unsafe_allow_html=True)

                # Patterns
                if file_record["pattern_matches"]:
                    st.write("**Patterns:**")
                    for pattern in file_record["pattern_matches"]:
                        st.write(f"• {pattern}")
    else:
        st.info(
            "No intelligent files harvested yet. Upload some files to see intelligence analysis!"
        )

with col2:
    st.header("🔍 Pattern Search")

    # Pattern search
    all_tags = list(stats["patterns_detected"].keys())
    if all_tags:
        selected_tag = st.selectbox("Search by tag:", all_tags)

        if st.button("Search"):
            matching_files = harvester.search_by_pattern(selected_tag)

            st.subheader(f"Files with #{selected_tag}")
            if matching_files:
                for file_record in matching_files:
                    st.write(
                        f"📄 {file_record['file_name']} ({file_record['intelligence_score']:.1%})"
                    )
            else:
                st.info("No files found with this tag")

    st.header("📈 Intelligence Distribution")

    # Simple intelligence distribution
    if stats["total_harvested"] > 0:
        with open(harvester.harvest_db, "r") as f:
            data = json.load(f)

        scores = [f["intelligence_score"] for f in data["harvested_files"]]

        # Create buckets
        buckets = {"0-20%": 0, "20-40%": 0, "40-60%": 0, "60-80%": 0, "80-100%": 0}
        for score in scores:
            if score < 0.2:
                buckets["0-20%"] += 1
            elif score < 0.4:
                buckets["20-40%"] += 1
            elif score < 0.6:
                buckets["40-60%"] += 1
            elif score < 0.8:
                buckets["60-80%"] += 1
            else:
                buckets["80-100%"] += 1

        for bucket, count in buckets.items():
            st.write(f"**{bucket}**: {count} files")
    else:
        st.info("No data available yet")

# Bottom section - Pattern Library
st.header("📚 Pattern Library")
with open(harvester.pattern_library, "r") as f:
    patterns = json.load(f)

for category, pattern_list in patterns.items():
    with st.expander(f"📂 {category.replace('_', ' ').title()}"):
        for pattern_info in pattern_list:
            st.write(f"**Pattern:** `{pattern_info['pattern']}`")
            st.write(f"**Tag:** #{pattern_info['tag']}")
            st.write(f"**Weight:** {pattern_info['weight']}")
            st.write("---")

# Footer
st.markdown("---")
st.markdown(
    "🌾 Harvester Intelligence System - Hash-based document analysis with pattern recognition"
)
