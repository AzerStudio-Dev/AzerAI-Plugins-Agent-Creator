
"""
AzerAI Agent Creator Plugin - Yeni AI Agentləri Yarat Alətləri
"""
import logging
import json
import asyncio
import subprocess
import sys
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
from livekit.agents import function_tool, RunContext, Agent, AgentSession
from livekit.plugins import google, openai
from dotenv import load_dotenv
import os

load_dotenv("../.env")

# AzerAI plugin sistemindən tool-ları al
AZERAI_AVAILABLE = False
_plugin_manager = None

def _get_plugin_manager():
    global AZERAI_AVAILABLE, _plugin_manager
    if _plugin_manager is not None:
        return _plugin_manager
    
    try:
        from azerai.plugins import plugin_manager
        _plugin_manager = plugin_manager
        AZERAI_AVAILABLE = True
        return plugin_manager
    except ImportError as e:
        AZERAI_AVAILABLE = False
        logger = logging.getLogger("AzerAI-Plugins-AgentCreator")
        logger.warning(f"AzerAI plugin sistemi tapılmadı, plugin tool-ları istifadə edilə bilməz: {e}")
        return None

logger = logging.getLogger("AzerAI-Plugins-AgentCreator")

class AgentCreatorTools:
    def __init__(self):
        self.agents_file = Path("multi-agents/azerai_created_agents.json")
        self.created_agents: Dict[str, Dict[str, Any]] = {}
        self.running_processes: Dict[str, subprocess.Popen] = {}
        self.session_ref = None
        self.loop_ref = None
        # Agent kodlarının yazılacağı plugins qovluğu
        self.multi_agents = Path(__file__).parent.parent.parent / "multi-agents"
        if not self.multi_agents.exists():
            self.multi_agents.mkdir(parents=True, exist_ok=True)
        self._ensure_agents_file()
        self._load_agents()

    def _ensure_agents_file(self):
        if not self.agents_file.exists():
            with open(self.agents_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)

    def _load_agents(self):
        try:
            if self.agents_file.exists():
                with open(self.agents_file, 'r', encoding='utf-8') as f:
                    self.created_agents = json.load(f)
        except Exception as e:
            logger.error(f"Ajanlar yüklənərkən xəta: {e}")

    def _save_agents(self):
        try:
            with open(self.agents_file, 'w', encoding='utf-8') as f:
                json.dump(self.created_agents, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Ajanlar yadda saxlanılarkən xəta: {e}")

    def _get_available_plugin_tools(self) -> Dict[str, Any]:
        """AzerAI plugin-lərindən mövcud tool-ları al"""
        plugin_mgr = _get_plugin_manager()
        if not plugin_mgr:
            return {}
        
        available_tools = {}
        try:
            for plugin_name, plugin_data in plugin_mgr.loaded_plugins.items():
                if 'tools' in plugin_data:
                    for tool in plugin_data['tools']:
                        tool_name = tool.__name__ if hasattr(tool, '__name__') else str(tool)
                        available_tools[tool_name] = {
                            'tool': tool,
                            'plugin': plugin_name,
                            'description': tool.__doc__ if hasattr(tool, '__doc__') else ''
                        }
        except Exception as e:
            logger.error(f"Plugin tool-ları alınarkən xəta: {e}")
        
        return available_tools

    def _update_session(self, ctx: RunContext):
        """LiveKit sessiyasını və event loop-u qeydə alır"""
        if not self.session_ref:
            self.session_ref = ctx.session
            self.loop_ref = asyncio.get_running_loop()
            logger.info("InterAgent əlaqəsi üçün sessiya referansı yeniləndi.")

    @function_tool()
    async def list_plugin_tools(self, ctx: RunContext) -> str:
        """AzerAI plugin-lərində mövcud olan bütün tool-ları siyahılayır."""
        available_tools = self._get_available_plugin_tools()
        
        if not available_tools:
            return "Mövcud plugin tool-u tapılmadı. AzerAI plugin sistemi yüklü olmaya bilər."
        
        tool_list = ["Mövcud Plugin Tool-ları:"]
        for tool_name, tool_info in available_tools.items():
            tool_list.append(f"- {tool_name} (Plugin: {tool_info['plugin']})")
            if tool_info['description']:
                tool_list.append(f"  Təsvir: {tool_info['description']}")
        
        return "\n".join(tool_list)

    @function_tool()
    async def create_agent(self, ctx: RunContext, agent_name: str, agent_prompt: str, agent_tools: List[str] = []) -> str:
        """Yeni bir AI ajanı yaradır. agent_tools parametri ilə plugin tool adlarını verə bilərsiniz."""
        if agent_name in self.created_agents:
            return f"Xəta: '{agent_name}' artıq mövcuddur."

        # Tool adlarını təsdiqlə
        available_tools = self._get_available_plugin_tools()
        invalid_tools = [tool for tool in agent_tools if tool not in available_tools]
        
        if invalid_tools:
            return f"Xəta: Etibarsız tool adları: {', '.join(invalid_tools)}. Mövcud tool-ları görmək üçün list_plugin_tools funksiyasından istifadə edin."

        self.created_agents[agent_name] = {
            "name": agent_name,
            "prompt": agent_prompt,
            "tools": agent_tools,
            "status": "created",
            "created_at": datetime.now().isoformat()
        }
        self._save_agents()
        return f"'{agent_name}' ajanı uğurla yaradıldı. Tool-lar: {', '.join(agent_tools) if agent_tools else 'Yoxdur'}"

    @function_tool()
    async def list_agents(self, ctx: RunContext) -> str:
        """Yaradılmış bütün AI ajanlarını siyahılayır."""
        if not self.created_agents:
            return "Hələ yaradılmış bir ajan tapılmadı."

        agent_list = ["Yaradılmış Ajanlar:"]
        for name, data in self.created_agents.items():
            status = "İşləyir" if name in self.running_processes else "Dayanıb"
            agent_list.append(f"- Ad: {name}, Status: {status}")
        return "\n".join(agent_list)

    @function_tool()
    async def start_agent(self, ctx: RunContext, agent_name: str) -> str:
        """Qeyd olunmuş AI ajanını ayrı bir prosesdə başladır."""
        
        if agent_name not in self.created_agents:
            return f"Xəta: '{agent_name}' tapılmadı."
        
        if agent_name in self.running_processes:
            if self.running_processes[agent_name].poll() is None:
                return f"'{agent_name}' artıq işləyir."

        agent_data = self.created_agents[agent_name]
        # Agent kodunu plugins qovluğuna yaz
        agent_code_path = self.multi_agents / f"{agent_name}.py"
        
        # Ajanın unikal bir identifikasiyası olmalı (Ana ajanla üst-üstə düşməməsi üçün)
        unique_identity = f"{agent_name}_{uuid.uuid4().hex[:4]}"
        
        # Plugin tool-larını al və import kodlarını yarat
        available_tools = self._get_available_plugin_tools()
        import_statements = []
        tool_imports = []
        
        for tool_name in agent_data['tools']:
            if tool_name in available_tools:
                tool_info = available_tools[tool_name]
                plugin_name = tool_info['plugin']
                # Plugin modul adını yarat
                module_name = plugin_name.replace('-', '_').lower()
                import_statements.append(f"from {module_name}.main import {tool_name}")
                tool_imports.append(tool_name)
        
        # Import kodlarını string-ə çevir
        imports_code = "\n".join(import_statements) if import_statements else "# Plugin tool import-ları yoxdur"
        tools_list_code = ", ".join(tool_imports) if tool_imports else "[]"
        
        full_code = f"""
import asyncio
import os
import json
import logging
from datetime import datetime
from dotenv import load_dotenv

from livekit import agents, api
from livekit.agents import AgentServer, JobContext, Agent, room_io, AgentSession, function_tool, RunContext
from livekit.api import UpdateParticipantRequest
from livekit.plugins import google, openai, silero

from azerai.auto_run import run_manager_script_in_background

# Plugin tool import-ları
{imports_code}

# Log səviyyəsini təyin et
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SubAgent-{agent_name}")

load_dotenv("../.env")

class SubAgent(Agent):
    def __init__(self, room) -> None:
        super().__init__(instructions=\"\"\"{agent_data['prompt']}\"\"\")
        self.room = room

    @function_tool()
    async def send_result_to_assistant(
        self,
        context: RunContext,
        task_name: str,
        result: str,
    ) -> str:
        \"\"\"Tapşırığın nəticəsini assistent ajanına göndərir.\"\"\"
        try:
            # Ana ajanın adını al (LIVEKIT_AGENT_NAME)
            import os
            main_agent_name = os.getenv("LIVEKIT_AGENT_NAME", "AzerAI")
            
            payload = json.dumps({{
                "sender": "{agent_name}",
                "target": main_agent_name,
                "status": "completed",
                "task": task_name,
                "result": result
            }}).encode('utf-8')
            
            await self.room.local_participant.publish_data(payload, reliable=True)
            logger.info("[Tool Tetiklendi] Assistanta nəticə göndərildi: %s", task_name)
            return f"Result for '{{task_name}}' successfully sent to the assistant."
        except Exception as e:
            return f"Failed to send result: {{str(e)}}"

server = AgentServer()

@server.rtc_session(agent_name="{agent_name}")
async def my_agent(ctx: JobContext):
    logger.info("Otağa bağlanılır: %s", ctx.room.name)
    subagent_instance = SubAgent(ctx.room)
    
    # Plugin tool-larını siyahıya əlavə et
    tools = [{tools_list_code}]
    
    ai_provider = os.getenv("AI_PROVIDER", "google").lower()
    if ai_provider == "openai":
        llm = openai.realtime.RealtimeModel()
    else:
        llm = google.realtime.RealtimeModel(voice="Zephyr")
    
    session = AgentSession(
        llm=llm,
        tools=tools,
        vad=silero.VAD.load(),
    )
    
    @ctx.room.on("data_received")
    def on_data_received(*args):
        try:
            if not args: return
            raw_data = args[0].data if hasattr(args[0], 'data') else args[0]
            payload = json.loads(raw_data.decode('utf-8'))
            
            # Yalnız özünə hədəflənən mesajları emal et
            target = payload.get("target")
            if target and target != "{agent_name}":
                return

            main_agent_name = os.getenv("LIVEKIT_AGENT_NAME", "AzerAI")

            if payload.get("sender") == main_agent_name and payload.get("action") == "execute_task":
                task_name = payload.get("task")
                
                async def process_task():
                    logger.info("Tapşırıq emal edilir: %s", task_name)
                    # LLM ilə tapşırığı həqiqətən emal et və tool-u istifadə edərək nəticəni göndər
                    await session.generate_reply(
                        instructions=f"Analyze this task: {{task_name}}. After analysis, use the send_result_to_assistant tool to send the result back to the assistant agent."
                    )
                    logger.info("Tapşırıq tamamlandı: %s", task_name)

                asyncio.create_task(process_task())
        except Exception as e:
            logger.error("Veri emal xətası: %s", e)

    await session.start(
        room=ctx.room,
        agent=subagent_instance,
        room_options=room_io.RoomOptions(
            video_input=room_io.VideoInputOptions(),
            text_input=False,
            text_output=False,
            audio_input=False,
            audio_output=False,
        ),
    )

    LIVEKIT_URL = os.getenv("LIVEKIT_URL")
    API_KEY = os.getenv("LIVEKIT_API_KEY")
    API_SECRET = os.getenv("LIVEKIT_API_SECRET")

    # LiveKit Server API ilə adını yeniləyək
    try:
        async with api.LiveKitAPI(LIVEKIT_URL, API_KEY, API_SECRET) as lkapi:
            await lkapi.room.update_participant(UpdateParticipantRequest(
                room=ctx.room.name,
                identity=ctx.room.local_participant.identity,
                name="{agent_name}",
                metadata="{agent_name}"
            ))
            logger.info("Ajan adı bulud serverində daimi olaraq yeniləndi!")
    except Exception as e:
        logger.error("Ajan adı yenilənərkən server xətası: %s", e)

    logger.info("--- '{agent_name}' AJANI AKTİV (ID: {unique_identity}) ---")

if __name__ == "__main__":
    # İdarəetmə tapşırığını auto_run modulundan başladırıq
    run_manager_script_in_background(target_agent="{agent_name}")
    
    # Ana LiveKit tətbiqini başladırıq
    agents.cli.run_app(server)
"""
        with open(agent_code_path, "w", encoding="utf-8") as f:
            f.write(full_code)

        try:
            # Mühit dəyişənlərini kopyala
            env = os.environ.copy()
            # plugins qovluğunun parent-ından işə sal (imports üçün)
            cwd_path = self.multi_agents.parent
            process = subprocess.Popen(
                [sys.executable, str(agent_code_path), "dev"],
                creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0,
                cwd=str(cwd_path),
                env=env
            )
            self.running_processes[agent_name] = process
            self.created_agents[agent_name]["status"] = "running"
            self._save_agents()
            return f"'{agent_name}' ajanı başladıldı. İdentifikasiya: {unique_identity}. Tool-lar: {', '.join(agent_data['tools']) if agent_data['tools'] else 'Yoxdur'}"
        except Exception as e:
            return f"Xəta: Ajan başladıla bilmədi: {e}"

    @function_tool()
    async def stop_agent(self, ctx: RunContext, agent_name: str) -> str:
        """Qeyd olunmuş AI ajanını dayandırır."""
        if agent_name in self.running_processes:
            self.running_processes[agent_name].terminate()
            del self.running_processes[agent_name]
            
        self.created_agents[agent_name]["status"] = "stopped"
        self._save_agents()
        return f"'{agent_name}' ajanı dayandırıldı."

    @function_tool()
    async def delete_agent(self, ctx: RunContext, agent_name: str) -> str:
        """Qeyd olunmuş AI ajanını silir. Ajan dayandırıldıqdan sonra silinir."""
        if agent_name not in self.created_agents:
            return f"Xəta: '{agent_name}' tapılmadı."
        
        # Əgər işləyirsə, əvvəl dayandır
        if agent_name in self.running_processes:
            self.running_processes[agent_name].terminate()
            del self.running_processes[agent_name]
        
        # Agent faylını sil
        agent_code_path = self.multi_agents / f"{agent_name}.py"
        if agent_code_path.exists():
            try:
                agent_code_path.unlink()
            except Exception as e:
                logger.error(f"Agent faylı silinərkən xəta: {e}")
        
        # Agent qeydini sil
        del self.created_agents[agent_name]
        self._save_agents()
        return f"'{agent_name}' ajanı uğurla silindi."

    @function_tool()
    async def delegate_task_to_agent(self, ctx: RunContext, agent_name: str, task_name: str) -> str:
        """
        Dərin analiz və hesablama tələb edən tapşırığı otaqdakı ajanə ötürür.
        
        Args:
            agent_name (str): Tapşırığın göndəriləcəyi ajanın adı.
            task_name (str): Ajanın icra edəcəyi tapşırığın adı və ya mətni.
        """
        self._update_session(ctx)
        
        room = None
        if hasattr(self.session_ref, 'room_io'):
            room = self.session_ref.room_io.room
        elif hasattr(self.session_ref, 'room'):
            room = self.session_ref.room

        if not room:
            logger.error("Aktiv LiveKit otağı (room) tapılmadı!")
            return "Xəta: Aktiv otaq bağlantısı yoxdur."

        try:
            # Ana ajanın adını al (LIVEKIT_AGENT_NAME)
            import os
            main_agent_name = os.getenv("LIVEKIT_AGENT_NAME", "AzerAI")
            
            # 🎯 PAYLOAD STRUKTURU:
            payload = json.dumps({
                "sender": main_agent_name,
                "target": f"{agent_name}",
                "action": "execute_task",
                "task": task_name
            }).encode('utf-8')
            
            # Məlumatı otağa (room) yayırıq, ajan bunu 'data_received' eventi ilə tutacaq
            await room.local_participant.publish_data(
                payload,
                reliable=True
            )
            
            logger.info(f"Uğurla '{agent_name}' ajanına tapşırıq göndərildi: {task_name}")
            return f"'{task_name}' tapşırığı '{agent_name}' ajanına uğurla göndərildi və icrası başladıldı."
            
        except Exception as e:
            logger.error(f"Ajanə məlumat göndərilərkən xəta: {e}")
            return f"Məlumat ötürülə bilmədi: {str(e)}"

agent_creator_tools = AgentCreatorTools()

create_agent = agent_creator_tools.create_agent
list_agents = agent_creator_tools.list_agents
list_plugin_tools = agent_creator_tools.list_plugin_tools
start_agent = agent_creator_tools.start_agent
stop_agent = agent_creator_tools.stop_agent
delete_agent = agent_creator_tools.delete_agent
delegate_task_to_agent = agent_creator_tools.delegate_task_to_agent
