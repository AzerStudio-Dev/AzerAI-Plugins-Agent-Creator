# 🚀 AzerAI Agent Creator Plugin

**AzerAI** - Azərbaycan dilində qabaqcıl səsli AI asistent yeni AI agentləri yarat üçün plugin

## Xüsusiyyətlər

- ✨ **Ajan Yaratma** - Yeni AI ajanları prompt və alətlərlə konfiqurasiya etmə.
- 🚀 **Ajan İdarəetmə** - Yaradılmış ajanları başlatma, dayandırma, silmə və siyahılama.
- 📈 **Genişlənəbilən** - Asan inteqrasiya.
- 🔧 **Alət İnteqrasiyası** - AzerAI-nin lokal və ya pip ilə quraşdırılmış pluginlərinin alətlərindən istifadə edir.

## Platform Dəstəyi

- 💻 **Windows** - Windows 10/11 dəstəklənir
- 🍎 **macOS** - macOS 10.15+ dəstəklənir  
- 🐧 **Linux** - Ubuntu, CentOS, Debian dəstəklənir
- 🐍 **Python** - Python 3.8+ tələb olunur

## Quraşdırma

```bash
pip install AzerAI-Plugins-Agent-Creator
```

## İstifadə

Plugin avtomatik olaraq AzerAI tərəfindən aşkar edilir.

### Əmrlər

- `"Mövcud alətləri siyahıla"` - AzerAI pluginlərində mövcud olan bütün alətləri siyahılayır.
- `"Yeni bir ajan yarat: Adı 'Hava Durumu', prompt 'Hava durumu haqqında məlumat ver', alətlər 'weather_tool'"` - Yeni bir ajan yaradır.
- `"Ajanlarımı siyahıla"` - Yaradılmış ajanları siyahılayır.
- `"Hava Durumu ajanını başlat"` - Qeyd olunmuş ajanı başladır.
- `"Hava Durumu ajanına 'hava durumu necədir' sual ver"` - İşləyən ajanə tapşırıq göndərir.
- `"Hava Durumu ajanını dayandır"` - Qeyd olunmuş ajanı dayandırır.
- `"Hava Durumu ajanını sil"` - Qeyd olunmuş ajanı silir.

## Fayl struktur

```
azerai_plugins_agent_creator/
├── __init__.py
├── info.py
├── main.py
└── prompts.py
```

## Asılılıqlar

- `livekit-agents` - AI agent framework
- `python-dotenv` - Ətraf mühit dəyişənlərini idarə etmək üçün

## 📄 Lisenziya

Bu layihə MIT Lisenziyası ilə lisenziyalaşdırılıb - [LICENSE](https://github.com/AzerStudio-Dev/AzerAI-Plugins-Agent-Creator/blob/main/LICENSE) faylına baxın.

## 📞 Əlaqə

- **Müəllif:** AzerStudio Dev
- **Email:** Info.AzerStudioDev@gmail.com
- **GitHub:** https://github.com/AzerStudio-Dev/AzerAI-Plugins-Agent-Creator
- **PyPI:** https://pypi.org/project/AzerAI-Plugins-Agent-Creator/

---

**🇦🇿 Azərbaycanın ilk tam plugin ekosistemli AI asistenti üçün plugin!** 🚀
