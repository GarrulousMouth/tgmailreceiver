import email.utils
import imaplib
import email
from email.header import decode_header


class MailImap:
    IMAP_SERVER = "imap.mail.ru"

    def __init__(self, username, mail_pass):
        self.mail_pass = mail_pass
        self.username = username
        self.imap = imaplib.IMAP4_SSL(self.IMAP_SERVER)
        self.imap.login(self.username, self.mail_pass)
        self.imap.select("INBOX")
        self.status, self.all_mails = self.imap.search(None, 'ALL')

    def get_last_mail(self, amount=-10):
        self.status, self.all_mails = self.imap.search(None, 'ALL')
        return self.all_mails[0].split()[-abs(amount):][::-1]

    def get_info_last_mail(self):
        data_email = self.get_last_mail()
        ls_info = []
        for i in data_email:
            d_message = {}
            _, data_message = self.imap.fetch(i, '(RFC822)')
            d_message['id'] = int(i)
            msg = email.message_from_bytes(data_message[0][1])
            
            # Получение информации об отправителе
            info_sender = []
            for title_sender, code in decode_header(msg['From']):
                if code:
                    info_sender.append(title_sender.decode(code))
                else:
                    if isinstance(title_sender, bytes):
                        info_sender.append(title_sender.decode('utf-8').strip())
                    else:
                        info_sender.append(title_sender)
            d_message['from'] = ' | '.join(info_sender)
            
            # Получение информации о заголовке письма
            info_subject = ''
            for title_subject, code in decode_header(msg['Subject']):
                # print(title_subject, code)
                if not isinstance(title_subject, str):
                    info_subject = title_subject.decode(code)
                else:
                    info_subject = title_subject
            d_message['subject'] = info_subject

            # Дата отправки
            info_date = email.utils.parsedate_to_datetime(msg['Date'])
            d_message['date'] = info_date.strftime('%d.%m.%Y | %H:%M')

            ls_info.append(d_message)
        return ls_info


if __name__ == '__main__':
    mail_box = MailImap()
    print(mail_box.get_info_last_mail())