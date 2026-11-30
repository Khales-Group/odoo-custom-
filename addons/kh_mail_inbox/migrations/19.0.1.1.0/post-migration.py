def migrate(cr, version):
    """The sent folder used to be scanned only for the messages it answers;
    its messages are now kept and shown («المرسل»): read it again from the
    start. The answered marks already found stay (kh_mail_reply)."""
    cr.execute("""
        UPDATE kh_mail_box
           SET sent_uidvalidity = NULL, sent_max_uid = 0, sent_min_uid = 0, sent_history_done = FALSE
    """)
