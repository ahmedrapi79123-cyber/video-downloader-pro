# Video Downloader PRO — دليل التثبيت

## تثبيت الحزمة

```bash
sudo dpkg -i video-downloader-pro_1.0_amd64.deb
```

## في حالة وجود مشكلة في التبعيات

```bash
sudo apt-get install -f
```

## إلغاء التثبيت

```bash
sudo dpkg -r video-downloader-pro
```

## تشغيل البرنامج

- **من قائمة التطبيقات**: ابحث عن "Video Downloader PRO"
- **من الطرفية**:
  ```bash
  video-downloader-pro
  ```

## الإعدادات

تُحفظ إعدادات البرنامج في:
```
~/.config/video-downloader-pro/settings.json
```

## المتطلبات (تُثبَّت تلقائيًا)

- python3
- python3-tk
- ffmpeg
- customtkinter
- yt-dlp
- pillow
