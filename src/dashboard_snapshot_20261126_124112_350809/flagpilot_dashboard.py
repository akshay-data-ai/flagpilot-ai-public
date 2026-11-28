with gr.Blocks(title="FlagPilot AI") as app:

    gr.Markdown("""
    # 🚩 FlagPilot AI

    ### Intelligent Experimentation & Release Management

    Powered by Flagsmith, Gemini AI and Python

    **Development Environment | Simulated Data**
    """)

    # TAB 1 - Dashboard
    with gr.Tab("📊 Dashboard"):

        gr.Markdown(get_dashboard_summary())

        gr.Plot(value=fig)

        gr.Dataframe(
            value=experiment_summary,
            interactive=False,
            label="Experiment Performance"
        )

    # TAB 2 - AI Analyst
    with gr.Tab("🧠 AI Analyst"):

        gr.Markdown(
            "## AI Experiment Analysis"
        )

        gr.Markdown(ai_analysis)

    # TAB 3 - AI Assistant
    with gr.Tab("💬 AI Assistant"):

        gr.Markdown("""
        ## Ask FlagPilot AI

        Ask questions about experiment performance,
        statistical significance and release decisions.
        """)

        question_box = gr.Textbox(
            label="Your Question",
            placeholder="Should we deploy Express Checkout?",
            lines=3
        )

        ask_button = gr.Button(
            "Ask FlagPilot AI",
            variant="primary"
        )

        answer_box = gr.Markdown()

        gr.Examples(
            examples=[
                ["Which checkout variant is performing better?"],
                ["Explain the p-value in simple terms."],
                ["Should we deploy Express Checkout?"],
                ["What are the risks of premature rollout?"],
                ["What should we do next?"]
            ],
            inputs=question_box
        )

        ask_button.click(
            fn=chat_with_flagpilot,
            inputs=question_box,
            outputs=answer_box
        )

    # TAB 4 - Human Approval
    with gr.Tab("🛡️ Human Approval"):

        gr.Markdown("## Human Approval Centre")

        gr.Markdown(
            "**Proposed Action:** "
            + recommendation["Recommended Action"]
        )

        gr.Markdown(recommendation["Reason"])

        gr.Markdown("""
        **Data Source:** Simulated

        **Production Rollout:** Blocked

        Approval records a review decision only.
        """)

        with gr.Row():

            approve_button = gr.Button(
                "Approve Recommendation",
                variant="primary"
            )

            reject_button = gr.Button(
                "Reject Recommendation"
            )

        approval_output = gr.Textbox(
            value="Pending Review",
            label="Approval Status",
            lines=5,
            interactive=False
        )

        rollout_button = gr.Button(
            "Test Production Safety Restriction"
        )

        rollout_output = gr.Textbox(
            label="Safety Check",
            interactive=False
        )

        rollout_button.click(
            fn=request_production_rollout,
            outputs=rollout_output
        )

    # TAB 5 - Audit History
    with gr.Tab("📋 Audit History"):

        gr.Markdown("## Human Decision Audit Log")

        audit_table = gr.Dataframe(
            value=pd.DataFrame(audit_log),
            interactive=False
        )

        refresh_button = gr.Button("Refresh Audit Log")

        refresh_button.click(
            fn=refresh_audit,
            outputs=audit_table
        )

    # TAB 6 - Flagsmith
    with gr.Tab("⚙️ Flagsmith Integration"):

        gr.Markdown("""
        ## Flagsmith Connection

        **Feature Flag:** checkout_experiment

        **Metric:** purchase_completed

        **Environment:** Development

        Use the button below to check the live connection.
        """)

        connection_button = gr.Button(
            "Check Live Connection"
        )

        connection_output = gr.Textbox(
            label="Connection Status",
            lines=5,
            interactive=False
        )

        connection_button.click(
            fn=check_flagsmith_connection,
            outputs=connection_output
        )

    # Connect approval buttons to audit history

    approve_button.click(
        fn=approve_action,
        outputs=[approval_output, audit_table]
    )

    reject_button.click(
        fn=reject_action,
        outputs=[approval_output, audit_table]
    )

    gr.Markdown("""
    ---

    **FlagPilot AI | Toggle Wars Hackathon 2026**

    Built using Flagsmith, Gemini, Pandas,
    SciPy, Plotly and Gradio.
    """)

print("FlagPilot AI application created!")