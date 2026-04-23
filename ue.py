import customtkinter as ctk
import psutil
import cpuinfo
import GPUtil
import wmi
import traceback
import platform
import datetime
from tkinter import messagebox
import os
import subprocess
import sys
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from collections import deque
import threading
import time
import json
import re
from tkinter import ttk
import random
from PIL import Image, ImageTk
import io

# Configuração inicial do CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Inicialização segura do WMI
try:
    wmi_client = wmi.WMI()
except:
    wmi_client = None

# =========================
# MUTEX PARA WINDOWS
# =========================

def create_mutex():
    """Cria um mutex para garantir única instância"""
    try:
        import win32event
        import win32api
        import winerror
        
        mutex_name = "HardwareDetectivePro_Mutex_{F7A8E9C1-2B3D-4E5F-8A9B-0C1D2E3F4A5B}"
        
        mutex = win32event.CreateMutex(None, False, mutex_name)
        
        if win32api.GetLastError() == winerror.ERROR_ALREADY_EXISTS:
            win32api.CloseHandle(mutex)
            return False
        
        return mutex
    except:
        return True

# Uso:
mutex_handle = create_mutex()
if mutex_handle is False:
    messagebox.showinfo(
        "Hardware Detective",
        "O programa já está em execução!"
    )
    sys.exit(0)

# =========================
# CLASSE DO CHATBOT MELHORADA
# =========================

class AdvancedHardwareChatbot:
    def __init__(self):
        self.context = {}
        self.conversation_history = []
        self.user_preferences = {}
        self.learning_data = {}
        
        # Base de conhecimento expandida
        self.knowledge_base = {
            "cpu": {
                "keywords": ["processador", "cpu", "core", "núcleo", "clock", "frequência", "overclock", "cooler"],
                "responses": [
                    "🔧 O processador (CPU) é o cérebro do seu computador. Aqui estão informações detalhadas:",
                    "⚡ Dicas avançadas para otimização da CPU:",
                    "🎯 Recomendações personalizadas para seu processador:"
                ],
                "tips": [
                    "• 🌡️ Temperatura ideal: abaixo de 80°C (acima disso pode causar thermal throttling)",
                    "• 💨 Mantenha os coolers limpos e a pasta térmica em boas condições",
                    "• 🔄 Verifique processos em segundo plano com high CPU usage no Task Manager",
                    "• ⚙️ Considere fazer undervolt para reduzir temperatura sem perder desempenho",
                    "• 📊 Monitore frequências com HWMonitor ou MSI Afterburner",
                    "• 🎮 Para jogos, priorize frequência alta sobre número de cores",
                    "• 💡 Desative programas de inicialização desnecessários no msconfig"
                ]
            },
            "gpu": {
                "keywords": ["placa de vídeo", "gpu", "video", "gráfica", "rtx", "gtx", "amd", "nvidia", "radeon"],
                "responses": [
                    "🎮 Sobre sua placa de vídeo (GPU):",
                    "🚀 Dicas para maximizar o desempenho gráfico:",
                    "🎯 Configurações recomendadas para sua GPU:"
                ],
                "tips": [
                    "• 🔄 Atualize os drivers sempre pela NVIDIA/AMD oficial (use DDU para limpeza)",
                    "• 🌡️ Mantenha temperatura abaixo de 85°C (acima disso pode danificar)",
                    "• ⚡ Para jogos competitivos, reduza qualidade gráfica para maximizar FPS",
                    "• 🎨 Use ferramentas como MSI Afterburner para overclock seguro",
                    "• 💨 Limpe os coolers da GPU a cada 3-6 meses",
                    "• 📊 Monitore uso de VRAM para evitar stuttering em jogos pesados",
                    "• 🔌 Certifique-se que o cabo de vídeo está na GPU dedicada, não na placa-mãe"
                ]
            },
            "ram": {
                "keywords": ["memória", "ram", "ddr", "memoria ram", "memória ram", "xmp", "dual channel"],
                "responses": [
                    "🧠 Sobre sua memória RAM:",
                    "⚡ Dicas para otimizar a RAM:",
                    "🎯 Recomendações para melhor desempenho:"
                ],
                "tips": [
                    "• 💡 Ative XMP/DOCP na BIOS para rodar na frequência máxima",
                    "• 🔄 Feche programas não utilizados para liberar memória",
                    "• ⚡ Use dual-channel para melhor desempenho (instale pares de módulos)",
                    "• 📊 Se uso > 80%, considere aumentar a capacidade",
                    "• 🛠️ Desative programas de inicialização automática no Task Manager",
                    "• 🔧 Use ferramentas como RAMMap para identificar vazamentos de memória",
                    "• 💾 Para edição de vídeo/3D, priorize quantidade sobre velocidade"
                ]
            },
            "temperatura": {
                "keywords": ["temperatura", "quente", "superaquecimento", "calor", "resfriamento", "cooler", "fan"],
                "responses": [
                    "🌡️ Sobre temperaturas e resfriamento:",
                    "❄️ Dicas para controlar a temperatura:",
                    "💨 Recomendações para melhorar o resfriamento:"
                ],
                "tips": [
                    "• 📊 Temperaturas ideais: CPU < 80°C, GPU < 85°C, SSD < 70°C",
                    "• 🧹 Limpe os filtros de poeira e coolers regularmente",
                    "• 🔄 Verifique se todos os coolers estão funcionando corretamente",
                    "• 💨 Melhore o fluxo de ar: front intake, rear/top exhaust",
                    "• 🔧 Considere trocar a pasta térmica a cada 1-2 anos",
                    "• 🌬️ Use software como FanControl para curvas personalizadas",
                    "• 📈 Monitore com HWInfo para identificar picos de temperatura"
                ]
            },
            "disco": {
                "keywords": ["disco", "hd", "ssd", "armazenamento", "espaço", "nvme", "sata"],
                "responses": [
                    "💾 Sobre armazenamento:",
                    "📁 Dicas para gerenciar discos:",
                    "⚡ Recomendações para melhor desempenho:"
                ],
                "tips": [
                    "• 💡 Mantenha pelo menos 15-20% de espaço livre no SSD",
                    "• 🧹 Use 'Limpeza de Disco' e 'Otimizar Unidades' regularmente",
                    "• ⚠️ NUNCA desfragmente SSDs (apenas HDs mecânicos)",
                    "• 🚀 Para SSDs NVMe, certifique-se que estão em slot PCIe correto",
                    "• 💾 Faça backup regular dos dados importantes (regra 3-2-1)",
                    "• 📊 Monitore a saúde do SSD com CrystalDiskInfo",
                    "• 🔄 Considere migrar para SSD se ainda usa HD como principal"
                ]
            },
            "jogos": {
                "keywords": ["jogo", "gaming", "games", "fps", "lag", "jogar", "stutter", "frame drop"],
                "responses": [
                    "🎮 Dicas para melhorar o desempenho em jogos:",
                    "⚡ Otimizações avançadas para gamers:",
                    "🎯 Configurações recomendadas para seu sistema:"
                ],
                "tips": [
                    "• ⚡ Ative o 'Modo Jogo' e 'Modo Desempenho' no Windows",
                    "• 🎮 Feche programas em segundo plano (navegador, Discord, etc)",
                    "• 🔄 Atualize drivers de GPU e DirectX",
                    "• 🎨 Ajuste configurações gráficas: reduza sombras, reflexos, anti-aliasing",
                    "• 📊 Monitore FPS com MSI Afterburner/RivaTuner",
                    "• ⚙️ Para jogos competitivos, priorize FPS sobre qualidade visual",
                    "• 💡 Desative V-Sync e Motion Blur para reduzir input lag"
                ]
            },
            "manutencao": {
                "keywords": ["manutenção", "limpeza", "cuidados", "prevenção", "cuidar", "conservar"],
                "responses": [
                    "🔧 Dicas de manutenção preventiva:",
                    "🛡️ Recomendações para manter seu PC saudável:",
                    "💪 Cuidados importantes para longevidade:"
                ],
                "tips": [
                    "• 🧹 Limpe fisicamente o computador a cada 3-6 meses",
                    "• 🔄 Mantenha Windows e drivers sempre atualizados",
                    "• 🛡️ Execute verificações de malware com Windows Defender ou Malwarebytes",
                    "• 💾 Faça backup semanal dos dados importantes",
                    "• 📊 Monitore temperaturas e uso de recursos regularmente",
                    "• ⚡ Use estabilizador/no-break para proteger contra surtos",
                    "• 🔋 Para notebooks, evite usar sobre superfícies macias que bloqueiam ventilação"
                ]
            },
            "overclock": {
                "keywords": ["overclock", "oc", "underclock", "undervolt", "boost", "performance"],
                "responses": [
                    "⚡ Sobre overclock e otimização:",
                    "🎯 Recomendações para overclock seguro:",
                    "⚠️ Cuidados importantes com overclock:"
                ],
                "tips": [
                    "• ⚠️ Overclock pode reduzir vida útil dos componentes",
                    "• 🌡️ Exija bom resfriamento antes de fazer overclock",
                    "• 🔧 Use ferramentas como MSI Afterburner (GPU) ou Intel XTU/AMD Ryzen Master (CPU)",
                    "• 📊 Aumente gradualmente, testando estabilidade a cada passo",
                    "• 💡 Undervolt pode reduzir temperatura sem perder desempenho",
                    "• 🛑 Não exceda 85°C para CPU e 90°C para GPU em overclock",
                    "• 🔄 Sempre faça stress test (Prime95, FurMark, AIDA64)"
                ]
            },
            "rede": {
                "keywords": ["rede", "internet", "wifi", "ethernet", "ping", "latência", "velocidade"],
                "responses": [
                    "🌐 Sobre conectividade de rede:",
                    "📡 Dicas para melhorar sua conexão:",
                    "⚡ Otimizações de rede para jogos:"
                ],
                "tips": [
                    "• 🔌 Prefira conexão cabeada (Ethernet) para menor latência",
                    "• 📶 Para Wi-Fi, use frequência 5GHz para jogos e 2.4GHz para alcance",
                    "• 🔄 Atualize drivers de placa de rede",
                    "• ⚙️ Configure DNS para Cloudflare (1.1.1.1) ou Google (8.8.8.8)",
                    "• 🛡️ Desative programas P2P em segundo plano",
                    "• 📊 Teste velocidade com speedtest.net",
                    "• 🔧 No roteador, priorize seu PC via QoS"
                ]
            },
            "bios": {
                "keywords": ["bios", "uefi", "firmware", "setup", "post", "boot"],
                "responses": [
                    "🔧 Sobre BIOS/UEFI:",
                    "⚙️ Configurações importantes na BIOS:",
                    "⚠️ Cuidados ao mexer na BIOS:"
                ],
                "tips": [
                    "• 🔄 Mantenha a BIOS atualizada para melhor compatibilidade",
                    "• ⚡ Ative XMP/DOCP para RAM rodar na velocidade correta",
                    "• 💨 Configure curvas de fan para melhor resfriamento",
                    "• 🚀 Ative Re-Size BAR (se GPU suportar) para melhor desempenho",
                    "• 🔌 Desative CSM se usar Windows 10/11 com UEFI",
                    "• ⚠️ Não altere configurações que não conhece",
                    "• 💾 Sempre anote configurações originais antes de modificar"
                ]
            }
        }
        
    def get_system_stats(self):
        """Obtém estatísticas atuais do sistema com mais detalhes"""
        try:
            cpu_percent = psutil.cpu_percent(interval=0.5)
            cpu_freq = psutil.cpu_freq()
            ram = psutil.virtual_memory()
            
            stats = f"""
╔══════════════════════════════════════════════════════════╗
║                    📊 ESTATÍSTICAS ATUAIS                 ║
╚══════════════════════════════════════════════════════════╝

🖥️  CPU:
   • Uso: {cpu_percent}% 
   • Frequência: {cpu_freq.current:.0f}MHz ({cpu_freq.max:.0f}MHz máx)
   • Processos: {len(psutil.pids())} ativos

🧠  MEMÓRIA RAM:
   • Uso: {ram.percent}%
   • Disponível: {ram.available / (1024**3):.1f} GB
   • Total: {ram.total / (1024**3):.1f} GB
"""
            
            # Temperatura da GPU
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    stats += f"""
🎮  GPU:
   • Modelo: {gpus[0].name[:30]}
   • Uso: {gpus[0].load*100:.1f}%
   • Temperatura: {gpus[0].temperature}°C
   • VRAM: {gpus[0].memoryUsed:.0f}MB / {gpus[0].memoryTotal:.0f}MB
"""
            except:
                pass
            
            # Espaço em disco
            for part in psutil.disk_partitions():
                if 'C:' in part.mountpoint:
                    uso = psutil.disk_usage(part.mountpoint)
                    stats += f"""
💾  ARMAZENAMENTO:
   • Disco C:: {uso.percent}% usado
   • Livre: {uso.free / (1024**3):.1f} GB
   • Total: {uso.total / (1024**3):.1f} GB
"""
                    break
            
            return stats
        except:
            return "⚠️ Não foi possível obter estatísticas agora"
    
    def analyze_question(self, question):
        """Analisa a pergunta com NLP simples"""
        question_lower = question.lower()
        
        # Verificar se é sobre recomendações específicas
        if any(word in question_lower for word in ["meu pc", "meu computador", "meu sistema"]):
            return self.get_personalized_recommendations()
        
        # Verificar se é sobre diagnóstico
        if any(word in question_lower for word in ["diagnóstico", "problema", "erro", "verificar"]):
            return self.get_diagnosis()
        
        # Verificar se é sobre estatísticas
        if any(word in question_lower for word in ["estatística", "status", "como está", "desempenho"]):
            return self.get_system_stats()
        
        # Verificar se é comparação de hardware
        if any(word in question_lower for word in ["melhor", "comparar", "diferença", "qual"]):
            return self.compare_hardware(question_lower)
        
        # Verificar se é sobre preços/recomendação de compra
        if any(word in question_lower for word in ["comprar", "preço", "recomendação", "custo", "investir"]):
            return self.get_purchase_recommendations()
        
        # Buscar na base de conhecimento
        best_match = None
        max_score = 0
        
        for category, data in self.knowledge_base.items():
            score = sum(1 for keyword in data["keywords"] if keyword in question_lower)
            if score > max_score:
                max_score = score
                best_match = category
        
        if best_match and max_score > 0:
            data = self.knowledge_base[best_match]
            response = f"**{data['responses'][0]}**\n\n"
            response += "\n".join(data["tips"])
            
            # Adicionar contexto específico
            if best_match in self.context:
                response += f"\n\n🔍 **Baseado no seu sistema:** {self.context[best_match]}"
            
            # Adicionar dica extra baseada no sistema atual
            extra_tip = self.get_extra_tip(best_match)
            if extra_tip:
                response += f"\n\n💡 **Dica personalizada:** {extra_tip}"
            
            return response
        
        # Verificar se é uma saudação
        if any(word in question_lower for word in ["oi", "olá", "opa", "eae", "hello", "hi"]):
            greetings = [
                "Olá! 👋 Como posso ajudar com seu hardware hoje?",
                "Oi! 🖥️ Em que posso auxiliar?",
                "Olá! 🛠️ Precisa de ajuda com algum componente?",
                "Hey! ⚡ Vamos otimizar seu PC hoje?"
            ]
            return random.choice(greetings)
        
        # Resposta padrão com sugestões
        return self.default_response()
    
    def get_extra_tip(self, category):
        """Gera dica extra baseada no estado atual do sistema"""
        try:
            if category == "cpu":
                cpu_percent = psutil.cpu_percent(interval=0.5)
                if cpu_percent > 80:
                    return f"Seu processador está com {cpu_percent}% de uso. Verifique processos em segundo plano!"
                elif cpu_percent > 60:
                    return f"CPU em {cpu_percent}% de uso. Considere fechar programas não utilizados."
            
            elif category == "ram":
                ram_percent = psutil.virtual_memory().percent
                if ram_percent > 85:
                    return f"RAM com {ram_percent}% de uso. Fechar programas pode ajudar muito!"
            
            elif category == "gpu":
                try:
                    gpus = GPUtil.getGPUs()
                    if gpus and gpus[0].temperature > 80:
                        return f"GPU em {gpus[0].temperature}°C. Verifique a ventilação!"
                except:
                    pass
            
            elif category == "temperatura":
                try:
                    gpus = GPUtil.getGPUs()
                    if gpus and gpus[0].temperature > 85:
                        return "Temperatura crítica detectada! Limpe os coolers imediatamente!"
                except:
                    pass
        except:
            pass
        return None
    
    def compare_hardware(self, question):
        """Compara diferentes tipos de hardware"""
        comparisons = {
            "ssd hd": "🔍 **SSD vs HD:**\n• SSD: Muito mais rápido (até 50x), silencioso, durável, ideal para sistema e programas\n• HD: Mais barato por GB, bom para armazenamento massivo, mas lento para jogos e sistema",
            "nvidia amd": "🔍 **NVIDIA vs AMD:**\n• NVIDIA: Melhor em Ray Tracing, DLSS, drivers mais estáveis, software NVENC para streaming\n• AMD: Melhor custo-benefício, mais VRAM, bom desempenho em rasterização, software mais aberto",
            "intel amd": "🔍 **Intel vs AMD:**\n• Intel: Melhor em jogos (atualmente), suporte a DDR5 e PCIe 5.0, QuickSync para edição\n• AMD: Melhor custo-benefício, mais eficiência energética, socket AM5 com longo suporte",
            "ddr4 ddr5": "🔍 **DDR4 vs DDR5:**\n• DDR4: Mais barato, maduro, boa performance para maioria\n• DDR5: Mais rápido, maior largura de banda, melhor para produtividade, mas mais caro"
        }
        
        for key, comparison in comparisons.items():
            if key in question:
                return comparison
        
        return "🔍 Para comparar hardware, pergunte sobre:\n• SSD vs HD\n• NVIDIA vs AMD\n• Intel vs AMD\n• DDR4 vs DDR5"
    
    def get_purchase_recommendations(self):
        """Recomenda upgrades baseado no hardware atual"""
        recommendations = []
        
        try:
            # Verificar RAM
            ram = psutil.virtual_memory()
            if ram.total < 8 * 1024**3:
                recommendations.append("💾 **Upgrade recomendado:** Aumente a RAM para 16GB ou mais")
            elif ram.total < 16 * 1024**3 and ram.percent > 85:
                recommendations.append("💾 **Considere:** Upgrade de RAM para 32GB se usar programas pesados")
            
            # Verificar SSD
            has_ssd = False
            for part in psutil.disk_partitions():
                if 'C:' in part.mountpoint:
                    try:
                        # Tentar detectar se é SSD
                        if 'SSD' in part.opts or 'NVMe' in part.opts:
                            has_ssd = True
                    except:
                        pass
            
            if not has_ssd:
                recommendations.append("💨 **Recomendação urgente:** Migre para SSD NVMe para ganhos enormes de desempenho!")
            
            # Verificar GPU
            try:
                gpus = GPUtil.getGPUs()
                if not gpus and psutil.virtual_memory().total < 16 * 1024**3:
                    recommendations.append("🎮 **Para jogos:** Considere adicionar uma GPU dedicada")
            except:
                pass
            
            # Recomendação de armazenamento
            for part in psutil.disk_partitions():
                if 'C:' in part.mountpoint:
                    uso = psutil.disk_usage(part.mountpoint)
                    if uso.percent > 90:
                        recommendations.append("💾 **Espaço crítico:** Adicione um segundo disco para dados")
                    break
            
            if not recommendations:
                recommendations.append("✅ **Seu sistema está bem configurado!** Para melhorar, considere:\n• Monitor com alta taxa de atualização (144Hz+)\n• Periféricos de melhor qualidade\n• Melhor sistema de resfriamento")
            
            return "🛒 **RECOMENDAÇÕES DE UPGRADE**\n\n" + "\n".join(recommendations)
        except:
            return "⚠️ Não foi possível gerar recomendações de compra agora"
    
    def get_personalized_recommendations(self):
        """Gera recomendações personalizadas baseadas no hardware atual"""
        recommendations = []
        warnings = []
        
        try:
            # Verificar CPU
            cpu_percent = psutil.cpu_percent(interval=0.5)
            if cpu_percent > 85:
                warnings.append("🔴 **CPU sobrecarregada:** Feche programas pesados ou considere upgrade")
                recommendations.append("• Verifique processos com alto consumo no Gerenciador de Tarefas")
                recommendations.append("• Desative programas de inicialização automática")
            elif cpu_percent > 65:
                recommendations.append("🟡 **CPU com uso moderado:** Monitore processos em segundo plano")
            
            # Verificar RAM
            ram = psutil.virtual_memory()
            if ram.percent > 90:
                warnings.append("🔴 **RAM crítica:** Sistema está usando memória virtual (mais lento)")
                recommendations.append("• Feche abas do navegador não utilizadas")
                recommendations.append("• Considere upgrade de RAM urgente")
            elif ram.percent > 75:
                recommendations.append("🟡 **Uso elevado de RAM:** Verifique programas em execução")
                recommendations.append("• Considere aumentar a RAM se usar programas pesados")
            
            # Verificar disco
            for part in psutil.disk_partitions():
                if 'C:' in part.mountpoint:
                    uso = psutil.disk_usage(part.mountpoint)
                    if uso.percent > 95:
                        warnings.append("🔴 **Disco C: crítico:** Sistema pode ficar instável")
                        recommendations.append("• Use 'Limpeza de Disco' para liberar espaço")
                        recommendations.append("• Mova arquivos grandes para outro disco")
                    elif uso.percent > 85:
                        recommendations.append("🟡 **Espaço em disco baixo:** Libere pelo menos 20GB")
                    break
            
            # Verificar GPU
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    if gpus[0].temperature > 85:
                        warnings.append(f"🔴 **GPU superaquecendo ({gpus[0].temperature}°C):** Risco de danos")
                        recommendations.append("• Limpe os coolers da GPU urgentemente")
                        recommendations.append("• Melhore o fluxo de ar no gabinete")
                    elif gpus[0].temperature > 75:
                        recommendations.append(f"🟡 **GPU quente ({gpus[0].temperature}°C):** Considere melhor resfriamento")
                    
                    if gpus[0].load * 100 > 95:
                        recommendations.append("🎮 **GPU no limite:** Reduza configurações gráficas em jogos")
            except:
                pass
            
            # Montar resposta
            response = ""
            if warnings:
                response += "⚠️ **ALERTAS CRÍTICOS** ⚠️\n\n"
                response += "\n".join(warnings) + "\n\n"
            
            response += "🎯 **RECOMENDAÇÕES PERSONALIZADAS**\n\n"
            response += "\n".join(recommendations) if recommendations else "✅ **Sistema em bom estado!** Continue com manutenção preventiva."
            
            # Adicionar sugestão de upgrade se aplicável
            if len(warnings) >= 2:
                response += "\n\n💡 **Sugestão de upgrade:** Baseado nos alertas, considere atualizar componentes problemáticos."
            
            return response
        except:
            return "⚠️ Não foi possível analisar seu sistema no momento."
    
    def get_diagnosis(self):
        """Faz um diagnóstico detalhado do sistema"""
        diagnosis = []
        issues = []
        
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=0.5)
            diagnosis.append(f"🔹 **CPU:** {cpu_percent}% de uso")
            if cpu_percent > 90:
                issues.append("⚠️ CPU com sobrecarga severa")
            elif cpu_percent > 70:
                issues.append("⚠️ Alta utilização de CPU")
            
            # RAM
            ram = psutil.virtual_memory()
            diagnosis.append(f"🔹 **RAM:** {ram.percent}% de uso ({ram.available / (1024**3):.1f}GB livre)")
            if ram.percent > 90:
                issues.append("⚠️ RAM crítica - sistema usando memória virtual")
            elif ram.percent > 75:
                issues.append("⚠️ Uso elevado de RAM")
            
            # Disco
            for part in psutil.disk_partitions():
                if 'C:' in part.mountpoint:
                    uso = psutil.disk_usage(part.mountpoint)
                    diagnosis.append(f"🔹 **Disco C::** {uso.percent}% usado ({uso.free / (1024**3):.1f}GB livre)")
                    if uso.percent > 95:
                        issues.append("⚠️ Espaço em disco crítico")
                    elif uso.percent > 85:
                        issues.append("⚠️ Espaço em disco baixo")
                    break
            
            # GPU
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    diagnosis.append(f"🔹 **GPU:** {gpus[0].temperature}°C, {gpus[0].load*100:.1f}% uso")
                    if gpus[0].temperature > 85:
                        issues.append("⚠️ GPU superaquecendo")
                    elif gpus[0].temperature > 75:
                        issues.append("⚠️ Temperatura GPU elevada")
            except:
                pass
            
            response = "🏥 **DIAGNÓSTICO DO SISTEMA**\n\n"
            response += "\n".join(diagnosis)
            
            if issues:
                response += "\n\n⚠️ **PROBLEMAS DETECTADOS:**\n" + "\n".join(issues)
            else:
                response += "\n\n✅ **Sistema saudável!** Nenhum problema crítico detectado."
            
            return response
        except:
            return "⚠️ Não foi possível realizar o diagnóstico agora."
    
    def default_response(self):
        """Resposta padrão com sugestões de perguntas"""
        return """
╔══════════════════════════════════════════════════════════╗
║              🤖 ASSISTENTE DE HARDWARE IA                ║
╚══════════════════════════════════════════════════════════╝

**💡 Posso ajudar com:**

🖥️ **Componentes:**
   • CPU/Processador - Otimização e cuidados
   • GPU/Placa de Vídeo - Desempenho e configurações
   • RAM/Memória - Gerenciamento e upgrades
   • Disco/HD/SSD - Manutenção e espaço

🌡️ **Monitoramento:**
   • Temperaturas - Controle térmico
   • Desempenho - Análise de recursos
   • Diagnóstico - Verificar problemas

🎮 **Otimizações:**
   • Jogos - Melhorar FPS e reduzir lag
   • Overclock - Performance extra segura
   • Rede - Reduzir ping e latência

🔧 **Manutenção:**
   • Limpeza - Cuidados preventivos
   • BIOS - Configurações avançadas
   • Drivers - Atualizações importantes

**❓ Exemplos de perguntas:**
   • "Como melhorar FPS nos jogos?"
   • "Meu PC está esquentando muito"
   • "Preciso de mais RAM?"
   • "Qual GPU comprar?"
   • "Fazer diagnóstico do sistema"
   • "SSD vs HD: qual escolher?"

💬 **Digite sua pergunta em português!**
"""
    
    def chat(self, user_input):
        """Processa a entrada do usuário e retorna a resposta"""
        timestamp = datetime.datetime.now().strftime("%H:%M")
        self.conversation_history.append({"user": user_input, "timestamp": timestamp})
        
        response = self.analyze_question(user_input)
        
        self.conversation_history.append({"bot": response, "timestamp": timestamp})
        
        # Manter apenas as últimas 20 interações
        if len(self.conversation_history) > 40:
            self.conversation_history = self.conversation_history[-40:]
        
        return response

# =========================
# CLASSE PARA GRÁFICOS MODERNOS
# =========================

class ModernRealtimeMonitor:
    def __init__(self, parent, max_points=120):
        self.parent = parent
        self.max_points = max_points
        
        # Armazenamento de dados históricos
        self.cpu_data = deque(maxlen=max_points)
        self.ram_data = deque(maxlen=max_points)
        self.gpu_data = deque(maxlen=max_points)
        self.gpu_temp_data = deque(maxlen=max_points)
        self.network_data = deque(maxlen=max_points)
        self.time_data = deque(maxlen=max_points)
        
        self.time_counter = 0
        self.is_running = False
        self.update_thread = None
        
        # Configuração de cores modernas
        self.colors = {
            'cpu': '#FF6B6B',
            'ram': '#4ECDC4',
            'gpu': '#45B7D1',
            'temp': '#FFA07A',
            'network': '#98D8C8',
            'background': '#1E1E2E',
            'grid': '#2A2A3A',
            'text': '#FFFFFF'
        }
        
        # Criar figura com estilo moderno
        plt.style.use('dark_background')
        self.fig = Figure(figsize=(12, 8), dpi=100, facecolor=self.colors['background'])
        self.fig.patch.set_facecolor(self.colors['background'])
        
        # Criar subplots com layout melhorado
        self.ax1 = self.fig.add_subplot(3, 2, 1)
        self.ax2 = self.fig.add_subplot(3, 2, 2)
        self.ax3 = self.fig.add_subplot(3, 2, 3)
        self.ax4 = self.fig.add_subplot(3, 2, 4)
        self.ax5 = self.fig.add_subplot(3, 2, 5)
        
        # Configurar gráficos
        self.setup_plots()
        
        # Canvas para embed no tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.parent)
        self.canvas.draw()
        
        # Frame de controles moderno
        self.control_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        self.control_frame.pack(fill="x", padx=15, pady=10)
        
        # Botões com ícones
        self.start_btn = ctk.CTkButton(
            self.control_frame,
            text="▶ Iniciar Monitoramento",
            command=self.start_monitoring,
            width=160,
            height=35,
            font=("Arial", 12, "bold"),
            fg_color="#2ECC71",
            hover_color="#27AE60"
        )
        self.start_btn.pack(side="left", padx=5)
        
        self.stop_btn = ctk.CTkButton(
            self.control_frame,
            text="⏸ Parar",
            command=self.stop_monitoring,
            width=120,
            height=35,
            font=("Arial", 12),
            state="disabled",
            fg_color="#E74C3C",
            hover_color="#C0392B"
        )
        self.stop_btn.pack(side="left", padx=5)
        
        self.clear_btn = ctk.CTkButton(
            self.control_frame,
            text="🗑 Limpar",
            command=self.clear_graphs,
            width=120,
            height=35,
            font=("Arial", 12),
            fg_color="#95A5A6",
            hover_color="#7F8C8D"
        )
        self.clear_btn.pack(side="left", padx=5)
        
        self.export_btn = ctk.CTkButton(
            self.control_frame,
            text="📊 Exportar Dados",
            command=self.export_data,
            width=140,
            height=35,
            font=("Arial", 12),
            fg_color="#3498DB",
            hover_color="#2980B9"
        )
        self.export_btn.pack(side="left", padx=5)
        
        # Label de status com animação
        self.status_frame = ctk.CTkFrame(self.control_frame, fg_color="transparent")
        self.status_frame.pack(side="right")
        
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="⏸ Monitoramento parado",
            font=("Arial", 12),
            text_color="#95A5A6"
        )
        self.status_label.pack()
        
        self.stats_label = ctk.CTkLabel(
            self.status_frame,
            text="",
            font=("Arial", 10),
            text_color="#7F8C8D"
        )
        self.stats_label.pack()
    
    def setup_plots(self):
        """Configura a aparência moderna dos gráficos"""
        plots_config = [
            (self.ax1, 'Uso da CPU', '%', self.colors['cpu'], 0, 100),
            (self.ax2, 'Uso da RAM', '%', self.colors['ram'], 0, 100),
            (self.ax3, 'Uso da GPU', '%', self.colors['gpu'], 0, 100),
            (self.ax4, 'Temperatura GPU', '°C', self.colors['temp'], 0, 100),
            (self.ax5, 'Rede (MB/s)', 'MB/s', self.colors['network'], 0, 50)
        ]
        
        self.lines = []
        
        for ax, title, ylabel, color, ymin, ymax in plots_config:
            ax.set_title(title, color=self.colors['text'], fontsize=12, fontweight='bold', pad=10)
            ax.set_xlabel('Tempo (s)', color=self.colors['text'], fontsize=10)
            ax.set_ylabel(ylabel, color=self.colors['text'], fontsize=10)
            ax.set_ylim(ymin, ymax)
            ax.grid(True, alpha=0.2, color=self.colors['grid'])
            ax.tick_params(colors=self.colors['text'])
            ax.set_facecolor(self.colors['background'])
            ax.spines['bottom'].set_color(self.colors['grid'])
            ax.spines['top'].set_color(self.colors['grid'])
            ax.spines['left'].set_color(self.colors['grid'])
            ax.spines['right'].set_color(self.colors['grid'])
            
            line, = ax.plot([], [], color=color, linewidth=2.5, alpha=0.8)
            ax.fill_between([], [], alpha=0.2, color=color)
            self.lines.append(line)
        
        # Ajustar layout
        self.fig.tight_layout(pad=3.0)
    
    def update_data(self):
        """Coleta e atualiza os dados em tempo real"""
        try:
            # Coletar dados
            cpu_percent = psutil.cpu_percent(interval=0.5)
            ram_percent = psutil.virtual_memory().percent
            
            # Dados da GPU
            gpu_percent = 0
            gpu_temp = 0
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    gpu_percent = gpus[0].load * 100
                    gpu_temp = gpus[0].temperature
            except:
                pass
            
            # Dados de rede
            net_io = psutil.net_io_counters()
            bytes_sent = net_io.bytes_sent / (1024**2)  # MB
            bytes_recv = net_io.bytes_recv / (1024**2)  # MB
            network_total = (bytes_sent + bytes_recv)
            
            # Adicionar aos buffers
            self.cpu_data.append(cpu_percent)
            self.ram_data.append(ram_percent)
            self.gpu_data.append(gpu_percent)
            self.gpu_temp_data.append(gpu_temp)
            self.network_data.append(network_total)
            self.time_data.append(self.time_counter)
            self.time_counter += 1
            
            # Atualizar gráficos
            self.update_plots()
            
            # Atualizar estatísticas
            self.update_stats(cpu_percent, ram_percent, gpu_temp)
            
        except Exception as e:
            print(f"Erro na coleta de dados: {e}")
    
    def update_stats(self, cpu, ram, temp):
        """Atualiza as estatísticas em tempo real"""
        stats_text = f"CPU: {cpu}% | RAM: {ram}% | GPU: {temp}°C"
        self.stats_label.configure(text=stats_text)
    
    def update_plots(self):
        """Atualiza os gráficos com os novos dados"""
        data_sets = [
            self.cpu_data, self.ram_data, self.gpu_data, 
            self.gpu_temp_data, self.network_data
        ]
        
        for i, (line, data) in enumerate(zip(self.lines, data_sets)):
            time_list = list(self.time_data)
            data_list = list(data)
            
            if time_list and data_list:
                line.set_data(time_list, data_list)
                self.fig.axes[i].relim()
                self.fig.axes[i].autoscale_view()
        
        # Redesenhar canvas
        self.canvas.draw_idle()
    
    def monitoring_loop(self):
        """Loop principal de monitoramento"""
        while self.is_running:
            self.update_data()
            time.sleep(1)
    
    def start_monitoring(self):
        """Inicia o monitoramento em tempo real"""
        if not self.is_running:
            self.is_running = True
            self.update_thread = threading.Thread(target=self.monitoring_loop, daemon=True)
            self.update_thread.start()
            
            self.start_btn.configure(state="disabled")
            self.stop_btn.configure(state="normal")
            self.status_label.configure(text="🟢 Monitorando em tempo real...", text_color="#2ECC71")
    
    def stop_monitoring(self):
        """Para o monitoramento"""
        self.is_running = False
        if self.update_thread:
            self.update_thread.join(timeout=1)
        
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.status_label.configure(text="⏸ Monitoramento parado", text_color="#95A5A6")
    
    def clear_graphs(self):
        """Limpa todos os gráficos"""
        self.cpu_data.clear()
        self.ram_data.clear()
        self.gpu_data.clear()
        self.gpu_temp_data.clear()
        self.network_data.clear()
        self.time_data.clear()
        self.time_counter = 0
        
        # Limpar linhas
        for line in self.lines:
            line.set_data([], [])
        
        self.canvas.draw_idle()
        self.status_label.configure(text="🧹 Gráficos limpos")
    
    def export_data(self):
        """Exporta os dados coletados para CSV"""
        if not self.cpu_data:
            messagebox.showinfo("Exportar", "Não há dados para exportar. Inicie o monitoramento primeiro.")
            return
        
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"hardware_monitor_{timestamp}.csv"
            
            with open(filename, 'w') as f:
                f.write("Tempo(s),CPU(%),RAM(%),GPU(%),Temperatura(°C),Rede(MB/s)\n")
                
                for i in range(len(self.time_data)):
                    f.write(f"{self.time_data[i]},")
                    f.write(f"{self.cpu_data[i] if i < len(self.cpu_data) else ''},")
                    f.write(f"{self.ram_data[i] if i < len(self.ram_data) else ''},")
                    f.write(f"{self.gpu_data[i] if i < len(self.gpu_data) else ''},")
                    f.write(f"{self.gpu_temp_data[i] if i < len(self.gpu_temp_data) else ''},")
                    f.write(f"{self.network_data[i] if i < len(self.network_data) else ''}\n")
            
            messagebox.showinfo("Exportar", f"Dados exportados com sucesso!\nArquivo: {filename}")
            self.status_label.configure(text=f"📁 Dados exportados: {filename}", text_color="#3498DB")
            self.app.after(3000, lambda: self.status_label.configure(text="⏸ Monitoramento parado"))
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar dados: {e}")

# =========================
# CLASSE PRINCIPAL DO APP MELHORADA
# =========================

class HardwareDetectorApp:
    def __init__(self):
        self.app = ctk.CTk()
        self.app.title("Hardware Detective Pro 2.0")
        self.app.geometry("1400x900")
        
        # Centralizar janela
        self.center_window()
        
        # Inicializar chatbot
        self.chatbot = AdvancedHardwareChatbot()
        
        # Criar interface
        self.create_ui()
        
        # Inicializar monitor
        self.realtime_monitor = None
        
        # Atualizar dados
        self.atualizar_todos_dados()
        
        # Autosave
        self.auto_save_enabled = True
        
        # Histórico de alertas
        self.alert_history = []
        
        # Iniciar verificação automática
        self.start_auto_monitor()
    
    def center_window(self):
        """Centraliza a janela na tela"""
        self.app.update_idletasks()
        width = self.app.winfo_width()
        height = self.app.winfo_height()
        x = (self.app.winfo_screenwidth() // 2) - (width // 2)
        y = (self.app.winfo_screenheight() // 2) - (height // 2)
        self.app.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_ui(self):
        # Container principal com padding
        main_container = ctk.CTkFrame(self.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Cabeçalho moderno
        header_frame = ctk.CTkFrame(main_container, height=100, corner_radius=15)
        header_frame.pack(fill="x", padx=10, pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # Título com ícone
        title_label = ctk.CTkLabel(
            header_frame, 
            text="🔍 HARDWARE DETECTIVE PRO 2.0", 
            font=("Arial", 28, "bold"),
            text_color="#2ECC71"
        )
        title_label.pack(side="left", padx=20, pady=20)
        
        # Subtítulo
        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="Análise avançada de hardware em tempo real",
            font=("Arial", 11),
            text_color="#95A5A6"
        )
        subtitle_label.pack(side="left", padx=10)
        
        # Data e hora com estilo
        self.time_label = ctk.CTkLabel(
            header_frame, 
            text="", 
            font=("Arial", 12, "bold"),
            text_color="#3498DB"
        )
        self.time_label.pack(side="right", padx=20)
        self.update_time()
        
        # Container para as abas
        self.tabview = ctk.CTkTabview(main_container, corner_radius=15)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Criar abas com ícones
        tabs = [
            "📊 Visão Geral",
            "📈 Monitor em Tempo Real",
            "💻 Processador",
            "🎮 Placa de Vídeo",
            "🧠 Memória RAM",
            "💾 Armazenamento",
            "🔌 Placa Mãe",
            "🌡️ Temperaturas",
            "💡 Recomendações",
            "🤖 Assistente IA"
        ]
        
        for tab in tabs:
            self.tabview.add(tab)
        
        # Criar conteúdo das abas
        self.create_overview_tab()
        self.create_realtime_tab()
        self.create_cpu_tab()
        self.create_gpu_tab()
        self.create_ram_tab()
        self.create_storage_tab()
        self.create_motherboard_tab()
        self.create_temperatures_tab()
        self.create_recommendations_tab()
        self.create_chatbot_tab()
        
        # Barra de status inferior
        status_frame = ctk.CTkFrame(main_container, height=35, corner_radius=10)
        status_frame.pack(fill="x", padx=10, pady=(10, 0))
        status_frame.pack_propagate(False)
        
        self.status_bar = ctk.CTkLabel(
            status_frame,
            text="✅ Sistema pronto",
            font=("Arial", 11),
            text_color="#95A5A6"
        )
        self.status_bar.pack(side="left", padx=15, pady=8)
        
        # Botão de atualização na barra de status
        refresh_btn = ctk.CTkButton(
            status_frame,
            text="🔄 Atualizar",
            command=self.atualizar_todos_dados,
            width=100,
            height=28,
            font=("Arial", 11),
            fg_color="#3498DB",
            hover_color="#2980B9"
        )
        refresh_btn.pack(side="right", padx=10, pady=3)
    
    def update_time(self):
        current_time = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self.time_label.configure(text=f"🕐 {current_time}")
        self.app.after(1000, self.update_time)
    
    def start_auto_monitor(self):
        """Inicia monitoramento automático de alertas"""
        def auto_check():
            try:
                # Verificar CPU
                cpu_percent = psutil.cpu_percent(interval=0.5)
                if cpu_percent > 90:
                    self.add_alert("ALTO USO DE CPU", f"CPU em {cpu_percent}% - Verifique processos!")
                
                # Verificar RAM
                ram_percent = psutil.virtual_memory().percent
                if ram_percent > 90:
                    self.add_alert("MEMÓRIA CRÍTICA", f"RAM em {ram_percent}% - Considere fechar programas!")
                
                # Verificar temperatura
                try:
                    gpus = GPUtil.getGPUs()
                    if gpus and gpus[0].temperature > 85:
                        self.add_alert("GPU SUPERAQUEcENDO", f"GPU em {gpus[0].temperature}°C - Verifique ventilação!")
                except:
                    pass
                
                # Verificar disco
                for part in psutil.disk_partitions():
                    if 'C:' in part.mountpoint:
                        uso = psutil.disk_usage(part.mountpoint)
                        if uso.percent > 95:
                            self.add_alert("DISCO CRÍTICO", f"Disco C: com {uso.percent}% cheio - Libere espaço!")
                        break
                
            except:
                pass
            
            # Agendar próxima verificação
            self.app.after(30000, auto_check)  # A cada 30 segundos
        
        auto_check()
    
    def add_alert(self, title, message):
        """Adiciona um alerta ao histórico"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        alert = f"[{timestamp}] ⚠️ {title}: {message}"
        
        if alert not in self.alert_history[-10:]:  # Evitar duplicatas
            self.alert_history.append(alert)
            self.status_bar.configure(text=alert, text_color="#E74C3C")
            self.app.after(5000, lambda: self.status_bar.configure(text="✅ Sistema pronto", text_color="#95A5A6"))
    
    def create_chatbot_tab(self):
        """Cria a aba do assistente virtual melhorada"""
        tab = self.tabview.tab("🤖 Assistente IA")
        
        # Container principal
        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header do chat
        chat_header = ctk.CTkFrame(main_frame, height=50, corner_radius=10)
        chat_header.pack(fill="x", padx=10, pady=(10, 5))
        
        ctk.CTkLabel(
            chat_header,
            text="🤖 Assistente IA de Hardware",
            font=("Arial", 16, "bold"),
            text_color="#2ECC71"
        ).pack(side="left", padx=15)
        
        ctk.CTkLabel(
            chat_header,
            text="Análise avançada em tempo real",
            font=("Arial", 11),
            text_color="#95A5A6"
        ).pack(side="left", padx=10)
        
        # Botão limpar histórico
        clear_chat_btn = ctk.CTkButton(
            chat_header,
            text="🗑 Limpar",
            command=self.clear_chat,
            width=100,
            height=30,
            font=("Arial", 11),
            fg_color="#E74C3C",
            hover_color="#C0392B"
        )
        clear_chat_btn.pack(side="right", padx=10)
        
        # Área de chat
        self.chat_display = ctk.CTkTextbox(
            main_frame, 
            font=("Segoe UI", 12), 
            wrap="word",
            corner_radius=10
        )
        self.chat_display.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Mensagem de boas-vindas
        welcome_msg = self.chatbot.default_response()
        self.chat_display.insert("1.0", welcome_msg)
        self.chat_display.configure(state="disabled")
        
        # Frame de entrada
        input_frame = ctk.CTkFrame(main_frame, corner_radius=10)
        input_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        # Campo de texto
        self.chat_input = ctk.CTkEntry(
            input_frame,
            placeholder_text="Digite sua pergunta sobre hardware...",
            height=45,
            font=("Arial", 12)
        )
        self.chat_input.pack(side="left", fill="x", expand=True, padx=(10, 10), pady=10)
        self.chat_input.bind("<Return>", lambda e: self.send_message())
        
        # Botão enviar
        send_btn = ctk.CTkButton(
            input_frame,
            text="Enviar ➤",
            command=self.send_message,
            width=100,
            height=45,
            font=("Arial", 12, "bold"),
            fg_color="#2ECC71",
            hover_color="#27AE60"
        )
        send_btn.pack(side="right", padx=10)
        
        # Botões rápidos
        quick_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        quick_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        quick_questions = [
            ("🏥 Diagnóstico", "diagnóstico"),
            ("🎯 Meu PC", "meu pc"),
            ("🎮 Jogos", "jogos"),
            ("🌡️ Temperatura", "temperatura"),
            ("🛠️ Manutenção", "manutenção"),
            ("⚡ Overclock", "overclock"),
            ("💾 SSD vs HD", "ssd hd"),
            ("🎨 Recomendação", "recomendação")
        ]
        
        for text, command in quick_questions:
            btn = ctk.CTkButton(
                quick_frame,
                text=text,
                command=lambda q=command: self.quick_question(q),
                width=110,
                height=32,
                font=("Arial", 11),
                fg_color="#34495E",
                hover_color="#2C3E50"
            )
            btn.pack(side="left", padx=3)
    
    def clear_chat(self):
        """Limpa o histórico do chat"""
        self.chat_display.configure(state="normal")
        self.chat_display.delete("1.0", "end")
        welcome_msg = self.chatbot.default_response()
        self.chat_display.insert("1.0", welcome_msg)
        self.chat_display.configure(state="disabled")
        self.status_bar.configure(text="🧹 Histórico do chat limpo")
        self.app.after(2000, lambda: self.status_bar.configure(text="✅ Sistema pronto"))
    
    def send_message(self):
        """Envia a mensagem do usuário para o chatbot"""
        user_message = self.chat_input.get().strip()
        if not user_message:
            return
        
        # Limpar input
        self.chat_input.delete(0, "end")
        
        # Habilitar textbox para edição
        self.chat_display.configure(state="normal")
        
        # Adicionar mensagem do usuário
        timestamp = datetime.datetime.now().strftime("%H:%M")
        self.chat_display.insert("end", f"\n\n{'─'*50}\n")
        self.chat_display.insert("end", f"🧑 **Você** [{timestamp}]: {user_message}\n")
        self.chat_display.see("end")
        
        # Processar resposta do chatbot
        response = self.chatbot.chat(user_message)
        
        # Adicionar resposta
        self.chat_display.insert("end", f"\n🤖 **Assistente** [{timestamp}]:\n{response}\n")
        self.chat_display.see("end")
        
        # Desabilitar textbox
        self.chat_display.configure(state="disabled")
        
        # Atualizar status
        self.status_bar.configure(text="🤖 Assistente respondeu")
        self.app.after(2000, lambda: self.status_bar.configure(text="✅ Sistema pronto"))
    
    def quick_question(self, question):
        """Função para perguntas rápidas"""
        self.chat_input.delete(0, "end")
        self.chat_input.insert(0, question)
        self.send_message()
    
    def create_overview_tab(self):
        tab = self.tabview.tab("📊 Visão Geral")
        
        # Grid layout
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_columnconfigure(1, weight=1)
        
        # Card de Sistema
        system_card = ctk.CTkFrame(tab, corner_radius=15)
        system_card.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(
            system_card,
            text="🖥️ INFORMAÇÕES DO SISTEMA",
            font=("Arial", 16, "bold"),
            text_color="#2ECC71"
        ).pack(pady=10)
        
        self.system_text = ctk.CTkTextbox(system_card, height=200, font=("Consolas", 11))
        self.system_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Card de Monitoramento
        monitor_card = ctk.CTkFrame(tab, corner_radius=15)
        monitor_card.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(
            monitor_card,
            text="📈 MONITORAMENTO",
            font=("Arial", 16, "bold"),
            text_color="#3498DB"
        ).pack(pady=10)
        
        self.monitor_text = ctk.CTkTextbox(monitor_card, height=200, font=("Consolas", 11))
        self.monitor_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Card de Status
        status_card = ctk.CTkFrame(tab, corner_radius=15)
        status_card.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(
            status_card,
            text="⚡ STATUS DOS COMPONENTES",
            font=("Arial", 16, "bold"),
            text_color="#E74C3C"
        ).pack(pady=10)
        
        self.status_text = ctk.CTkTextbox(status_card, height=150, font=("Consolas", 11))
        self.status_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def create_realtime_tab(self):
        """Cria a aba de gráficos em tempo real melhorada"""
        tab = self.tabview.tab("📈 Monitor em Tempo Real")
        
        # Container principal
        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Criar monitor moderno
        self.realtime_monitor = ModernRealtimeMonitor(main_frame)
        self.realtime_monitor.canvas.get_tk_widget().pack(fill="both", expand=True)
    
    def create_cpu_tab(self):
        tab = self.tabview.tab("💻 Processador")
        
        self.cpu_text = ctk.CTkTextbox(tab, font=("Consolas", 11))
        self.cpu_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def create_gpu_tab(self):
        tab = self.tabview.tab("🎮 Placa de Vídeo")
        
        self.gpu_text = ctk.CTkTextbox(tab, font=("Consolas", 11))
        self.gpu_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def create_ram_tab(self):
        tab = self.tabview.tab("🧠 Memória RAM")
        
        self.ram_text = ctk.CTkTextbox(tab, font=("Consolas", 11))
        self.ram_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def create_storage_tab(self):
        tab = self.tabview.tab("💾 Armazenamento")
        
        self.storage_text = ctk.CTkTextbox(tab, font=("Consolas", 11))
        self.storage_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def create_motherboard_tab(self):
        tab = self.tabview.tab("🔌 Placa Mãe")
        
        self.motherboard_text = ctk.CTkTextbox(tab, font=("Consolas", 11))
        self.motherboard_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def create_temperatures_tab(self):
        tab = self.tabview.tab("🌡️ Temperaturas")
        
        self.temp_text = ctk.CTkTextbox(tab, font=("Consolas", 11))
        self.temp_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def create_recommendations_tab(self):
        tab = self.tabview.tab("💡 Recomendações")
        
        self.recommendations_text = ctk.CTkTextbox(tab, font=("Consolas", 11))
        self.recommendations_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    # =========================
    # FUNÇÕES DE COLETA DE DADOS MELHORADAS
    # =========================
    
    def get_system_info(self):
        try:
            boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.datetime.now() - boot_time
            
            return f"""╔══════════════════════════════════════════════════════════╗
║                    INFORMAÇÕES DO SISTEMA                 ║
╚══════════════════════════════════════════════════════════╝

📌 Sistema Operacional: {platform.system()} {platform.release()}
🔄 Versão: {platform.version()}
🏗️ Arquitetura: {platform.machine()}
💻 Processador: {platform.processor()}
🖥️ Nome do Computador: {platform.node()}

⏱️  Inicialização: {boot_time.strftime('%d/%m/%Y %H:%M:%S')}
⌛ Tempo Ativo: {uptime.days} dias, {uptime.seconds//3600} horas, {(uptime.seconds//60)%60} minutos
"""
        except:
            return "Erro ao obter informações do sistema"
    
    def get_monitoring_info(self):
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            ram = psutil.virtual_memory()
            cpu_freq = psutil.cpu_freq()
            
            return f"""╔══════════════════════════════════════════════════════════╗
║                    MONITORAMENTO ATUAL                    ║
╚══════════════════════════════════════════════════════════╝

🖥️  CPU:
   • Uso: {cpu_percent}%
   • Frequência: {cpu_freq.current:.0f}MHz / {cpu_freq.max:.0f}MHz

🧠  MEMÓRIA RAM:
   • Uso: {ram.percent}%
   • Disponível: {ram.available / (1024**3):.2f} GB
   • Total: {ram.total / (1024**3):.2f} GB

📊  PROCESSOS:
   • Em execução: {len(psutil.pids())}
   • Threads: {sum(p.num_threads() for p in psutil.process_iter(['pid']))}
"""
        except:
            return "Erro ao obter monitoramento"
    
    def get_cpu_detailed(self):
        try:
            cpu = cpuinfo.get_cpu_info()
            uso = psutil.cpu_percent(interval=1)
            uso_por_core = psutil.cpu_percent(interval=1, percpu=True)
            cpu_freq = psutil.cpu_freq()
            
            texto = f"""╔══════════════════════════════════════════════════════════╗
║                INFORMAÇÕES DO PROCESSADOR                ║
╚══════════════════════════════════════════════════════════╝

📌 Modelo: {cpu.get('brand_raw', 'Desconhecido')}
🏗️ Arquitetura: {cpu.get('arch', 'Desconhecida')}
📏 Bits: {cpu.get('bits', '?')}
⚡ Frequência: {cpu_freq.current:.0f}MHz (Base: {cpu_freq.min:.0f}MHz | Máx: {cpu_freq.max:.0f}MHz)
💾 Caches: L2: {cpu.get('l2_cache_size', '?')} | L3: {cpu.get('l3_cache_size', '?')}

📊 ESTATÍSTICAS DE USO
{'─'*50}
🌐 Uso Global: {uso}%

📈 Uso por Núcleo:
"""
            
            for i, uso_core in enumerate(uso_por_core):
                bar = "█" * int(uso_core / 5) + "░" * (20 - int(uso_core / 5))
                texto += f"   Core {i:2d}: [{bar}] {uso_core}%\n"
            
            # Tentar obter mais informações via WMI
            if wmi_client:
                try:
                    for proc in wmi_client.Win32_Processor():
                        texto += f"""
{'─'*50}
🔧 INFORMAÇÕES ADICIONAIS
🔹 Cores Físicos: {proc.NumberOfCores}
🔹 Cores Lógicos: {proc.NumberOfLogicalProcessors}
🔹 Socket: {proc.SocketDesignation}
🔹 Fabricante: {proc.Manufacturer}
🔹 Família: {proc.Family}
"""
                        break
                except:
                    pass
            
            return texto
        except Exception as e:
            return f"Erro ao detectar CPU: {str(e)}"
    
    def get_gpu_detailed(self):
        try:
            gpus = GPUtil.getGPUs()
            if not gpus:
                return "Nenhuma GPU dedicada encontrada.\nUsando gráficos integrados do processador."
            
            texto = ""
            for i, gpu in enumerate(gpus):
                uso_bar = "█" * int(gpu.load * 20) + "░" * (20 - int(gpu.load * 20))
                mem_bar = "█" * int(gpu.memoryUtil * 20) + "░" * (20 - int(gpu.memoryUtil * 20))
                temp_bar = "█" * int(gpu.temperature / 5) + "░" * (20 - int(gpu.temperature / 5))
                
                texto += f"""╔══════════════════════════════════════════════════════════╗
║              INFORMAÇÕES DA PLACA DE VÍDEO              ║
╚══════════════════════════════════════════════════════════╝

🎮 GPU {i+1}: {gpu.name}
{'─'*50}
📊 Uso: [{uso_bar}] {gpu.load*100:.1f}%
💾 Memória: [{mem_bar}] {gpu.memoryUsed:.0f}MB / {gpu.memoryTotal:.0f}MB ({gpu.memoryUtil*100:.1f}%)
🌡️ Temperatura: [{temp_bar}] {gpu.temperature}°C

"""
                
                # Recomendações baseadas na temperatura
                if gpu.temperature > 85:
                    texto += "⚠️ ATENÇÃO: Temperatura muito alta! Verifique a ventilação.\n"
                elif gpu.temperature > 75:
                    texto += "⚠️ Temperatura elevada. Considere melhorar o resfriamento.\n"
                
                texto += "\n"
            
            return texto
        except Exception as e:
            return f"Erro ao detectar GPU: {str(e)}"
    
    def get_ram_detailed(self):
        try:
            ram = psutil.virtual_memory()
            ram_total = ram.total / (1024**3)
            ram_used = ram.used / (1024**3)
            ram_available = ram.available / (1024**3)
            
            # Barra de uso
            uso_bar = "█" * int(ram.percent / 5) + "░" * (20 - int(ram.percent / 5))
            
            texto = f"""╔══════════════════════════════════════════════════════════╗
║                   INFORMAÇÕES DA MEMÓRIA RAM              ║
╚══════════════════════════════════════════════════════════╝

📊 Uso: [{uso_bar}] {ram.percent}%
{'─'*50}
📦 Total: {ram_total:.2f} GB
💾 Em Uso: {ram_used:.2f} GB
✅ Disponível: {ram_available:.2f} GB

"""
            
            # Módulos instalados
            texto += f"""
{'─'*50}
🔧 MÓDULOS INSTALADOS
"""
            
            if wmi_client:
                try:
                    modules = wmi_client.Win32_PhysicalMemory()
                    for i, module in enumerate(modules, 1):
                        capacidade = int(module.Capacity) / (1024**3)
                        texto += f"""
📀 Módulo {i}:
   • Fabricante: {module.Manufacturer or 'Desconhecido'}
   • Capacidade: {capacidade:.0f} GB
   • Velocidade: {module.Speed} MHz
   • Tipo: {self.get_memory_type(module.MemoryType)}
   • Slot: {module.DeviceLocator or 'Não identificado'}
"""
                except Exception as e:
                    texto += f"\nErro ao obter detalhes dos módulos: {str(e)}"
            
            # Recomendações
            texto += f"""
{'─'*50}
💡 RECOMENDAÇÕES
"""
            if ram.percent > 90:
                texto += "⚠️ CRÍTICO: RAM quase esgotada! Feche programas não utilizados.\n"
                texto += "💡 Considere aumentar a memória RAM para melhor desempenho.\n"
            elif ram.percent > 75:
                texto += "⚠️ ALERTA: Uso elevado de RAM. Considere fechar programas.\n"
            else:
                texto += "✅ Uso de RAM dentro do normal.\n"
            
            return texto
        except Exception as e:
            return f"Erro ao detectar RAM: {str(e)}"
    
    def get_memory_type(self, type_code):
        types = {
            20: "DDR",
            21: "DDR2",
            22: "DDR3",
            24: "DDR4",
            26: "DDR5",
            0: "Desconhecido"
        }
        return types.get(type_code, f"Tipo {type_code}")
    
    def get_storage_detailed(self):
        try:
            texto = """╔══════════════════════════════════════════════════════════╗
║               UNIDADES DE ARMAZENAMENTO                  ║
╚══════════════════════════════════════════════════════════╝

"""
            
            # Discos físicos
            if wmi_client:
                try:
                    for i, disk in enumerate(wmi_client.Win32_DiskDrive(), 1):
                        capacidade = int(disk.Size) / (1024**3)
                        texto += f"""
📀 DISCO {i}: {disk.Model}
{'─'*50}
   • Capacidade: {capacidade:.1f} GB
   • Interface: {disk.InterfaceType or 'Desconhecida'}
   • Partições: {disk.Partitions}
"""
                except:
                    texto += "Erro ao obter discos físicos\n"
            
            # Partições
            texto += f"""
{'─'*50}
📂 PARTIÇÕES
"""
            for part in psutil.disk_partitions():
                try:
                    uso = psutil.disk_usage(part.mountpoint)
                    uso_bar = "█" * int(uso.percent / 5) + "░" * (20 - int(uso.percent / 5))
                    
                    texto += f"""
💾 {part.device} - {part.mountpoint}
   • Sistema: {part.fstype}
   • Total: {uso.total / (1024**3):.1f} GB
   • Usado: {uso.used / (1024**3):.1f} GB
   • Livre: {uso.free / (1024**3):.1f} GB
   • Uso: [{uso_bar}] {uso.percent}%
"""
                    
                    # Recomendações
                    if uso.percent > 95:
                        texto += "   ⚠️ CRÍTICO: Disco quase cheio! Libere espaço imediatamente.\n"
                    elif uso.percent > 85:
                        texto += "   ⚠️ ALERTA: Espaço em disco baixo.\n"
                except:
                    pass
            
            return texto
        except Exception as e:
            return f"Erro ao detectar discos: {str(e)}"
    
    def get_motherboard_detailed(self):
        try:
            texto = """╔══════════════════════════════════════════════════════════╗
║              INFORMAÇÕES DA PLACA MÃE                   ║
╚══════════════════════════════════════════════════════════╝

"""
            if wmi_client:
                try:
                    for board in wmi_client.Win32_BaseBoard():
                        texto += f"""
🔧 PLACA MÃE
{'─'*50}
   • Fabricante: {board.Manufacturer}
   • Modelo: {board.Product}
   • Serial: {board.SerialNumber}
   • Versão: {board.Version or 'Não disponível'}
"""
                        break
                    
                    # BIOS
                    for bios in wmi_client.Win32_BIOS():
                        texto += f"""
🔧 INFORMAÇÕES DA BIOS
{'─'*50}
   • Fabricante: {bios.Manufacturer}
   • Versão: {bios.SMBIOSBIOSVersion}
   • Data: {bios.ReleaseDate}
"""
                        break
                except:
                    texto += "Informações não disponíveis\n"
            else:
                texto += "WMI não disponível\n"
            
            return texto
        except Exception as e:
            return f"Erro ao detectar placa-mãe: {str(e)}"
    
    def get_temperatures_detailed(self):
        try:
            texto = """╔══════════════════════════════════════════════════════════╗
║              MONITORAMENTO DE TEMPERATURAS              ║
╚══════════════════════════════════════════════════════════╝

"""
            
            # CPU Temperature
            try:
                temps = psutil.sensors_temperatures()
                if temps:
                    for sensor, entries in temps.items():
                        texto += f"\n📊 {sensor.upper()}:\n{'─'*50}\n"
                        for entry in entries:
                            temp_bar = "█" * int(entry.current / 5) + "░" * (20 - int(entry.current / 5))
                            texto += f"   {entry.label or 'Sensor'}: [{temp_bar}] {entry.current}°C"
                            if entry.high:
                                texto += f" (Máx: {entry.high}°C)"
                            if entry.critical:
                                texto += f" ⚠️ (Crítico: {entry.critical}°C)"
                            texto += "\n"
                else:
                    texto += "⚠️ Sensores de temperatura não detectados\n"
            except:
                texto += "Não foi possível ler sensores de temperatura\n"
            
            # Temperaturas das GPUs
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    texto += f"\n🎮 TEMPERATURAS DAS GPUs:\n{'─'*50}\n"
                    for gpu in gpus:
                        temp_bar = "█" * int(gpu.temperature / 5) + "░" * (20 - int(gpu.temperature / 5))
                        texto += f"   {gpu.name}: [{temp_bar}] {gpu.temperature}°C"
                        if gpu.temperature > 85:
                            texto += " ⚠️ MUITO ALTA! Verifique ventilação!"
                        elif gpu.temperature > 75:
                            texto += " ⚠️ Temperatura elevada"
                        texto += "\n"
            except:
                pass
            
            return texto
        except Exception as e:
            return f"Erro ao detectar temperaturas: {str(e)}"
    
    def get_component_status(self):
        try:
            status = []
            
            # CPU Status
            cpu_percent = psutil.cpu_percent(interval=1)
            if cpu_percent > 90:
                status.append("🔴 PROCESSADOR: Sobrecarga crítica - Verifique processos")
            elif cpu_percent > 70:
                status.append("🟡 PROCESSADOR: Alta utilização - Monitore uso")
            else:
                status.append("🟢 PROCESSADOR: Funcionamento normal")
            
            # RAM Status
            ram_percent = psutil.virtual_memory().percent
            if ram_percent > 90:
                status.append("🔴 MEMÓRIA RAM: Crítico - Sistema usando memória virtual")
            elif ram_percent > 75:
                status.append("🟡 MEMÓRIA RAM: Uso elevado - Feche programas não utilizados")
            else:
                status.append("🟢 MEMÓRIA RAM: Funcionamento normal")
            
            # Disk Status
            for part in psutil.disk_partitions():
                try:
                    uso = psutil.disk_usage(part.mountpoint)
                    if uso.percent > 95:
                        status.append(f"🔴 DISCO {part.device}: Crítico - Libere espaço imediatamente")
                    elif uso.percent > 85:
                        status.append(f"🟡 DISCO {part.device}: Espaço baixo - Considere limpeza")
                except:
                    pass
            
            # GPU Status
            try:
                gpus = GPUtil.getGPUs()
                for gpu in gpus:
                    if gpu.temperature > 85:
                        status.append(f"🔴 GPU {gpu.name[:20]}: Temperatura crítica - Melhore resfriamento")
                    elif gpu.temperature > 75:
                        status.append(f"🟡 GPU {gpu.name[:20]}: Temperatura elevada - Monitore")
                    else:
                        status.append(f"🟢 GPU {gpu.name[:20]}: Temperatura normal")
            except:
                pass
            
            return "\n".join(status) if status else "✅ Todos os componentes estão funcionando normalmente"
        except:
            return "Erro ao verificar status dos componentes"
    
    def get_recommendations_detailed(self):
        try:
            recommendations = []
            warnings = []
            
            # Verificar CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            if cpu_percent > 90:
                warnings.append("🔴 CPU com utilização extremamente alta (>90%)")
                recommendations.append("• Feche programas pesados ou em segundo plano")
                recommendations.append("• Verifique processos suspeitos no Gerenciador de Tarefas")
                recommendations.append("• Considere upgrade de processador se frequente")
            elif cpu_percent > 70:
                recommendations.append("🟡 CPU com utilização elevada. Considere otimizar processos")
            
            # Verificar RAM
            ram = psutil.virtual_memory()
            if ram.percent > 90:
                warnings.append("🔴 Memória RAM crítica (<10% disponível)")
                recommendations.append("• Feche abas do navegador não utilizadas")
                recommendations.append("• Considere aumentar a memória RAM para 16GB ou mais")
                recommendations.append("• Desative programas de inicialização automática")
            elif ram.percent > 75:
                recommendations.append("🟡 Uso elevado de RAM. Monitore programas em execução")
            
            # Verificar discos
            for part in psutil.disk_partitions():
                try:
                    uso = psutil.disk_usage(part.mountpoint)
                    if uso.percent > 95:
                        warnings.append(f"🔴 Disco {part.device} com espaço crítico")
                        recommendations.append(f"• Libere espaço no disco {part.device}")
                        recommendations.append("• Use o 'Limpeza de Disco' do Windows")
                        recommendations.append("• Mova arquivos grandes para outro disco")
                    elif uso.percent > 85:
                        recommendations.append(f"🟡 Espaço baixo no disco {part.device}")
                        recommendations.append(f"• Considere liberar espaço no {part.device}")
                except:
                    pass
            
            # Verificar temperaturas
            try:
                gpus = GPUtil.getGPUs()
                for gpu in gpus:
                    if gpu.temperature > 85:
                        warnings.append(f"🔴 GPU {gpu.name[:30]} superaquecendo ({gpu.temperature}°C)")
                        recommendations.append("• Verifique as ventoinhas da GPU")
                        recommendations.append("• Considere melhorar a ventilação do gabinete")
                        recommendations.append("• Limpe os coolers e filtros de poeira")
                    elif gpu.temperature > 75:
                        recommendations.append(f"🟡 Temperatura elevada na GPU {gpu.name[:30]}")
                        recommendations.append("• Monitore a temperatura da GPU")
            except:
                pass
            
            # Recomendações gerais de manutenção
            recommendations.append("\n📋 RECOMENDAÇÕES GERAIS:")
            recommendations.append("• Mantenha o Windows e drivers atualizados")
            recommendations.append("• Execute verificações de malware regularmente")
            recommendations.append("• Faça backup dos dados importantes (regra 3-2-1)")
            recommendations.append("• Limpe fisicamente o computador a cada 6 meses")
            recommendations.append("• Monitore as temperaturas e uso de recursos")
            recommendations.append("• Considere ativar XMP/DOCP na BIOS para melhor desempenho da RAM")
            
            # Montar texto final
            texto = ""
            if warnings:
                texto += "╔══════════════════════════════════════════════════════════╗\n"
                texto += "║                    ⚠️ ALERTAS CRÍTICOS                     ║\n"
                texto += "╚══════════════════════════════════════════════════════════╝\n\n"
                texto += "\n".join(warnings) + "\n\n"
            
            texto += "╔══════════════════════════════════════════════════════════╗\n"
            texto += "║                   💡 RECOMENDAÇÕES                        ║\n"
            texto += "╚══════════════════════════════════════════════════════════╝\n\n"
            texto += "\n".join(recommendations)
            
            return texto
        except Exception as e:
            return f"Erro ao gerar recomendações: {str(e)}"
    
    # =========================
    # ATUALIZAÇÃO DOS DADOS
    # =========================
    
    def atualizar_todos_dados(self):
        try:
            self.status_bar.configure(text="🔄 Atualizando dados...", text_color="#3498DB")
            self.app.update()
            
            # Atualizar todas as abas
            self.cpu_text.delete("1.0", "end")
            self.cpu_text.insert("1.0", self.get_cpu_detailed())
            
            self.gpu_text.delete("1.0", "end")
            self.gpu_text.insert("1.0", self.get_gpu_detailed())
            
            self.ram_text.delete("1.0", "end")
            self.ram_text.insert("1.0", self.get_ram_detailed())
            
            self.storage_text.delete("1.0", "end")
            self.storage_text.insert("1.0", self.get_storage_detailed())
            
            self.motherboard_text.delete("1.0", "end")
            self.motherboard_text.insert("1.0", self.get_motherboard_detailed())
            
            self.temp_text.delete("1.0", "end")
            self.temp_text.insert("1.0", self.get_temperatures_detailed())
            
            self.recommendations_text.delete("1.0", "end")
            self.recommendations_text.insert("1.0", self.get_recommendations_detailed())
            
            # Atualizar aba Visão Geral
            self.system_text.delete("1.0", "end")
            self.system_text.insert("1.0", self.get_system_info())
            
            self.monitor_text.delete("1.0", "end")
            self.monitor_text.insert("1.0", self.get_monitoring_info())
            
            self.status_text.delete("1.0", "end")
            self.status_text.insert("1.0", self.get_component_status())
            
            self.status_bar.configure(text="✅ Dados atualizados com sucesso!", text_color="#2ECC71")
            
            # Reset status após 3 segundos
            self.app.after(3000, lambda: self.status_bar.configure(text="✅ Sistema pronto", text_color="#95A5A6"))
            
        except Exception as e:
            self.status_bar.configure(text=f"❌ Erro ao atualizar: {str(e)[:50]}", text_color="#E74C3C")
            with open("erro_detalhado.txt", "w") as f:
                f.write(traceback.format_exc())
    
    def run(self):
        self.app.mainloop()

# =========================
# EXECUÇÃO PRINCIPAL
# =========================

if __name__ == "__main__":
    app = HardwareDetectorApp()
    app.run()