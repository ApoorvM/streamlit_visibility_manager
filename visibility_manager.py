import pandas as pd
import numpy as np
import streamlit as st
import uuid
from datetime import datetime, timedelta

from math import ceil

# Feature detection for newer Streamlit APIs
_HAS_DIALOG = hasattr(st, "dialog")
_HAS_POPOVER = hasattr(st, "popover")



class VisibilityManager:
    """A class to manage visibility settings for backtests with a clean table interface."""

    def __init__(self):
        # Initialize the backtest data if it doesn't exist in session state
        if 'backtest_data' not in st.session_state:
            # Generate random data for 20 rows
            n_rows = 20
            # Generate random dates within the last 30 days
            base = datetime.now()
            dates = [base - timedelta(days=np.random.randint(0, 30)) for _ in range(n_rows)]

            df = pd.DataFrame(
                {
                    'Run_ID': [str(uuid.uuid4())[:8] for _ in range(n_rows)],
                    'Backtest_Name': [f'Backtest_{i + 1}' for i in range(n_rows)],
                    'Backtest_ID': [f'BT{str(i + 1).zfill(3)}' for i in range(n_rows)],
                    'Created_At': dates,
                    'Visible': [bool(np.random.choice([True, False])) for _ in range(n_rows)],
                }
            )

            # Sort by Created_At in descending order
            df = df.sort_values('Created_At', ascending=False)
            st.session_state.backtest_data = df

        # Initialize toggle history if not exists
        if 'toggle_history' not in st.session_state:
            st.session_state.toggle_history = {}

        # Initialize visibility changes tracker if it doesn't exist (reserved for future use)
        if 'visibility_changes' not in st.session_state:
            st.session_state.visibility_changes = {}

    def show_visibility_manager_page(self):
        """
        Display the visibility manager page with backtest data and visibility toggles
        """
        st.title("Visibility Manager")

        # Back button
        if st.button("\u2190 Back to Dashboard", type="secondary", use_container_width=False):
            st.session_state.show_manager = False
            st.rerun()

        st.write("### Backtest Visibility Settings")

        # Get the dataframe from session state (copy for display purposes)
        df = st.session_state.backtest_data.copy()

        # Format the Created_At column for display only
        df['Created_At'] = df['Created_At'].dt.strftime('%Y-%m-%d %H:%M')

        # CSS for table styling (single, de-duplicated block)
        st.markdown(
            """
            <style>
            .stMarkdown {margin-bottom: 0px;}
            .row-divider { border-bottom: 1px solid rgba(49, 51, 63, 0.2); margin: 2px 0px; padding: 5px 0px; }
            </style>
            """,
            unsafe_allow_html=True,
        )

        # --- Search across Backtest_Name, Run_ID, Backtest_ID ---

        with st.container():
            # Simple search bar without a clear button
            default_val = st.session_state.get('search_query_input', st.session_state.get('search_query', ''))
            st.text_input(
                "Search",
                key="search_query_input",
                value=default_val,
                placeholder="Search by Backtest Name, Run ID, or Backtest ID",
                label_visibility="collapsed",
            )

        q = st.session_state.get('search_query_input', '')
        # Keep a mirror value that is NOT bound to a widget key
        st.session_state['search_query'] = q
        if q != st.session_state.get('last_search_query', ''):
            st.session_state.page_index = 0
            st.session_state['last_search_query'] = q

        original_total = len(df)
        if q:
            mask = (
                df['Backtest_Name'].str.contains(q, case=False, na=False)
                | df['Run_ID'].str.contains(q, case=False, na=False)
                | df['Backtest_ID'].str.contains(q, case=False, na=False)
            )
            df_filtered = df.loc[mask]
        else:
            df_filtered = df

        st.caption(f"Showing {len(df_filtered)} of {original_total} backtests")

        # --- Pagination controls ---
        total_rows = len(df_filtered)
        if 'page_size' not in st.session_state:
            st.session_state.page_size = 10
        if 'page_index' not in st.session_state:
            st.session_state.page_index = 0  # zero-based

        with st.container():
            top_cols = st.columns([1, 2, 6, 3])
            with top_cols[0]:
                page_size = st.selectbox(
                    "Rows/page",
                    options=[10, 25, 50, 100],
                    index=[10, 25, 50, 100].index(st.session_state.page_size)
                    if st.session_state.page_size in [10, 25, 50, 100]
                    else 0,
                    key="page_size_select",
                )
                if page_size != st.session_state.page_size:
                    st.session_state.page_size = page_size
                    st.session_state.page_index = 0
            with top_cols[1]:
                max_pages = max(1, ceil(total_rows / st.session_state.page_size))
                st.caption(f"Total: {total_rows} · Pages: {max_pages}")
            with top_cols[2]:
                pass  # spacer
            with top_cols[3]:
                nav_cols = st.columns([1, 1, 2])
                with nav_cols[0]:
                    if st.button("◀ Prev", disabled=st.session_state.page_index <= 0, use_container_width=True):
                        st.session_state.page_index = max(0, st.session_state.page_index - 1)
                with nav_cols[1]:
                    if st.button("Next ▶", disabled=(st.session_state.page_index >= max_pages - 1), use_container_width=True):
                        st.session_state.page_index = min(max_pages - 1, st.session_state.page_index + 1)
                with nav_cols[2]:
                    # Page indicator (1-based display)
                    st.write(
                        f"**Page:** {st.session_state.page_index + 1} / {max_pages}"
                    )

        # Compute slice for current page
        start_idx = st.session_state.page_index * st.session_state.page_size
        end_idx = start_idx + st.session_state.page_size
        df_page = df_filtered.iloc[start_idx:end_idx]

        # Table header
        header_cols = st.columns([3, 4, 3, 4, 2])
        with header_cols[0]:
            st.write("**Run ID**")
        with header_cols[1]:
            st.write("**Backtest Name**")
        with header_cols[2]:
            st.write("**Backtest ID**")
        with header_cols[3]:
            st.write("**Created At**")
        with header_cols[4]:
            st.write("**Visible**")

        # Divider after header
        st.markdown('<div class="row-divider"></div>', unsafe_allow_html=True)

        # Rows
        with st.container():
            for _, row in df_page.iterrows():
                cols = st.columns([3, 4, 3, 4, 2])

                with cols[0]:
                    st.text(row['Run_ID'])
                with cols[1]:
                    st.text(row['Backtest_Name'])
                with cols[2]:
                    st.text(row['Backtest_ID'])
                with cols[3]:
                    st.text(row['Created_At'])
                with cols[4]:
                    run_id = row['Run_ID']
                    toggle_key = f"toggle_{run_id}"
                    current_visible = bool(row['Visible'])

                    new_state = st.toggle(
                        "",
                        value=current_visible,
                        key=toggle_key,
                        label_visibility="collapsed",
                    )

                    # If toggled, record history and update the source DataFrame in session_state
                    if new_state != current_visible:
                        history = st.session_state.toggle_history
                        if run_id not in history:
                            history[run_id] = {
                                'initial_state': current_visible,
                                'actions': [(current_visible, new_state)],
                                'backtest_name': row['Backtest_Name'],
                            }
                        else:
                            # Append using last final state as previous
                            prev_final = history[run_id]['actions'][-1][1]
                            history[run_id]['actions'].append((prev_final, new_state))

                        # Update the authoritative data in session_state by locating the row by Run_ID
                        idx = st.session_state.backtest_data[
                            st.session_state.backtest_data['Run_ID'] == run_id
                        ].index[0]
                        st.session_state.backtest_data.at[idx, 'Visible'] = new_state

                # Divider between rows
                st.markdown('<div class="row-divider"></div>', unsafe_allow_html=True)

        # Bottom pagination (duplicate controls for convenience)
        with st.container():
            max_pages = max(1, ceil(total_rows / st.session_state.page_size))
            bottom_cols = st.columns([1, 1, 3, 6, 1])
            with bottom_cols[0]:
                if st.button("◀ Prev", key="prev_bottom", disabled=st.session_state.page_index <= 0, use_container_width=True):
                    st.session_state.page_index = max(0, st.session_state.page_index - 1)
            with bottom_cols[1]:
                if st.button("Next ▶", key="next_bottom", disabled=(st.session_state.page_index >= max_pages - 1), use_container_width=True):
                    st.session_state.page_index = min(max_pages - 1, st.session_state.page_index + 1)
            with bottom_cols[3]:
                st.progress((st.session_state.page_index + 1) / max_pages)
            with bottom_cols[4]:
                st.caption(f"Page {st.session_state.page_index + 1}/{max_pages}")
            st.markdown('<div class="row-divider"></div>', unsafe_allow_html=True)

        # Apply changes button (opens confirmation modal)
        st.write("")  # spacing
        if st.button("Apply Visibility Changes", type="primary"):
            history = st.session_state.get('toggle_history', {})
            if history:
                pending = {"to_visible": [], "to_hidden": [], "sql": []}
                for run_id, h in history.items():
                    initial_state = h['initial_state']
                    final_state = h['actions'][-1][1]
                    if initial_state == final_state:
                        continue
                    # Find current row to grab IDs for SQL
                    row = st.session_state.backtest_data[
                        st.session_state.backtest_data['Run_ID'] == run_id
                    ].iloc[0]
                    backtest_id = row['Backtest_ID']
                    name = h['backtest_name']
                    if final_state:
                        pending['to_visible'].append({
                            'name': name, 'run_id': run_id, 'backtest_id': backtest_id
                        })
                    else:
                        pending['to_hidden'].append({
                            'name': name, 'run_id': run_id, 'backtest_id': backtest_id
                        })
                    sql_line = f"UPDATE backtests SET visible = {1 if final_state else 0} WHERE backtest_id = '{backtest_id}';"
                    pending['sql'].append(sql_line)
                if pending['to_visible'] or pending['to_hidden']:
                    st.session_state.pending_changes = pending
                    st.session_state.confirm_mode = "dialog" if _HAS_DIALOG else "inline"
                    st.session_state.show_confirm = True
                else:
                    st.info("No effective visibility changes to apply.")
            else:
                st.info("No visibility changes to apply.")

        # Confirmation UI: prefer real dialog when available; otherwise inline panel
        if st.session_state.get('show_confirm', False):
            pending = st.session_state.get('pending_changes', {"to_visible": [], "to_hidden": [], "sql": []})
            mode = st.session_state.get('confirm_mode', 'inline')

            def _render_confirm_body():
                col_left, col_right = st.columns(2)
                with col_left:
                    st.markdown("**Changed to Hidden**")
                    if pending['to_hidden']:
                        for item in pending['to_hidden']:
                            st.write(f"- {item['name']} (Run {item['run_id']}, {item['backtest_id']})")
                    else:
                        st.caption("No changes")
                with col_right:
                    st.markdown("**Changed to Visible**")
                    if pending['to_visible']:
                        for item in pending['to_visible']:
                            st.write(f"- {item['name']} (Run {item['run_id']}, {item['backtest_id']})")
                    else:
                        st.caption("No changes")
                st.markdown("---")
                c1, c2 = st.columns([1, 1])
                with c1:
                    if st.button("Confirm & Apply", type="primary", key="confirm_apply"):
                        # Print SQL to server logs (not to the UI)
                        for _sql in pending.get('sql', []):
                            try:
                                print(_sql)
                            except Exception:
                                pass
                        # Clear state, hide panel, and navigate back to dashboard
                        st.session_state.toggle_history = {}
                        st.session_state.pending_changes = {"to_visible": [], "to_hidden": [], "sql": []}
                        st.session_state.show_confirm = False
                        st.session_state.show_manager = False  # go back to main dashboard page
                        st.rerun()
                with c2:
                    if st.button("Cancel", key="cancel_apply"):
                        st.session_state.pending_changes = {"to_visible": [], "to_hidden": [], "sql": []}
                        st.session_state.show_confirm = False
                        st.rerun()

            if mode == 'dialog' and _HAS_DIALOG:
                # Use Streamlit's native dialog if available
                st.dialog("Confirm visibility changes")(_render_confirm_body)()
            else:
                # Inline fallback
                st.warning("Review the visibility changes below, then confirm to apply.")
                _render_confirm_body()
