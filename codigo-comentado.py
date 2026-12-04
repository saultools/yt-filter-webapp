"""    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "thumbnail": st.column_config.ImageColumn("Thumb", width="small"),
            "url": st.column_config.LinkColumn("Link", display_text="Watch"),
            "position": st.column_config.NumberColumn("#", width="small"),
        },
    )
"""

"""
with st.form("playlist_form"):
    link = st.text_input(
        "Link de la lista de reproducción",
        placeholder="https://www.youtube.com/playlist?list=PLxxxxxxxx",
    )
    submitted = st.form_submit_button("Cargar lista de reproducción")
"""