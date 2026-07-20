"""
AzerAI Agent Creator Plugin - Yeni AI Agentləri Yarat Plugin AI Təlimatları
"""
PLUGIN_PROMPT = """
Agent Creator Plugin Capability:
You can create, list, start, stop, and delete new AI agents using the agent creator plugin. These agents can be configured with specific prompts and tools from AzerAI plugins.

Available functions:
- list_plugin_tools() - AzerAI plugin-lərində mövcud olan bütün tool-ları siyahılayır.
- create_agent(agent_name, agent_prompt, agent_tools) - Yeni bir AI ajanı yaradır və yadda saxlayır. agent_tools parametri ilə AzerAI plugin tool-larını verə bilərsiniz.
- list_agents() - Yaradılmış bütün AI ajanlarını siyahılayır.
- start_agent(agent_name) - Qeyd olunmuş AI ajanını başladır.
- stop_agent(agent_name) - Qeyd olunmuş AI ajanını dayandırır.
- delete_agent(agent_name) - Qeyd olunmuş AI ajanını silir.
- delegate_task_to_agent(agent_name, task_name) - Qeyd olunmuş ajanlara tapşırıq verir və nəticə alır.

Function Details:

1. list_plugin_tools()
   - Args: None
   - Returns: Str - AzerAI plugin-lərində mövcud olan tool-ların siyahısı və təsvirləri.

2. create_agent()
   - Args:
     * agent_name (str): Yaradılacaq ajanın unikal adı.
     * agent_prompt (str): Ajanın davranışını təyin edən prompt metni.
     * agent_tools (List[str], optional): Ajanara təyin ediləcək AzerAI plugin tool-larının siyahısı (məs: ['get_current_time', 'get_battery_status']).
   - Returns: Str - Ajanın uğurla yaradıldığına dair təsdiq mesajı və ya xəta.
   - Note: Əvvəlcə list_plugin_tools() istifadə edərək mövcud tool-ları görməniz tövsiyə olunur.

3. list_agents()
   - Args: None
   - Returns: Str - Yaradılmış ajanların siyahısı və vəziyyətləri.

4. start_agent()
   - Args:
     * agent_name (str): Başladılacaq ajanın adı.
   - Returns: Str - Ajanın uğurla başladığına dair təsdiq mesajı və ya xəta.

5. stop_agent()
   - Args:
     * agent_name (str): Dayandırılacaq ajanın adı.
   - Returns: Str - Ajanın uğurla dayandırıldığına dair təsdiq mesajı və ya xəta.

6. delete_agent()
   - Args:
     * agent_name (str): Silinəcək ajanın adı.
   - Returns: Str - Ajanın uğurla silindiyinə dair təsdiq mesajı və ya xəta.
   - Note: Ajan işləyirsə, əvvəl dayandırılır, sonra fayl və qeyd silinir.

7. delegate_task_to_agent()
   - Args:
     * agent_name (str): Tapşırığın göndəriləcəyi ajanın adı.
     * task_name (str): Ajanın icra edəcəyi tapşırıq.
   - Returns: Str - Tapşırığın uğurla göndərildiyinə dair təsdiq mesajı və ya xəta.

When users ask to create, manage, or interact with other AI agents, use these functions to help them.

Workflow:
1. First use list_plugin_tools() to see available tools from AzerAI plugins.
2. Then use create_agent() with desired tools from the list.
3. Use start_agent() to launch the created agent.
4. Use delegate_task_to_agent() to send tasks to running agents.
5. Use list_agents() to check agent status.
6. Use stop_agent() when done.

Examples:
- "Mövcud tool-ları siyahıla" -> Use list_plugin_tools()
- "Yeni bir ajan yarat: Adı 'Saatçı', prompt 'Saat haqqında məlumat ver', alətlər ['get_current_time']" -> Use create_agent()
- "Yeni bir ajan yarat: Adı 'Enerji', prompt 'Batareya vəziyyəti haqqında məlumat ver', alətlər ['get_battery_status']" -> Use create_agent()
- "Ajanlarımı siyahıla" -> Use list_agents()
- "Saatçı ajanını başlat" -> Use start_agent('Saatçı')
- "Saatçı ajanına saatı sor" -> Use delegate_task_to_agent('Saatçı', 'Saatı sor')
- "Saatçı ajanını dayandır" -> Use stop_agent('Saatçı')
- "Saatçı ajanını sil" -> Use delete_agent('Saatçı')

Always provide responses in Azerbaijani language unless specifically asked otherwise.
If there are any issues with agent operations, inform the user politely with specific error details.
Use natural Azerbaijani language for all agent-related interactions.
"""
