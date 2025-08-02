from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star, register
from astrbot.api import logger
import json
import os
import time  # 添加这行导入
from typing import Dict, List

@register(
    "command_catalog",
    "开发者",
    "AstrBot指令目录管理系统",
    "1.0.0"
)
class CommandCatalogPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)
        self.commands_file = os.path.join("data", "command_catalog", "commands.json")
        os.makedirs(os.path.dirname(self.commands_file), exist_ok=True)
        
        # 加载已有指令
        self.commands: Dict[str, dict] = self._load_commands()
        
        # 注册插件自己的命令
        self._register_plugin_commands()

    def _load_commands(self) -> Dict[str, dict]:
        """从文件加载已保存的指令"""
        try:
            if os.path.exists(self.commands_file):
                with open(self.commands_file, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"加载指令目录失败: {e}")
        return {}

    def _save_commands(self):
        """保存指令到文件"""
        try:
            with open(self.commands_file, "w", encoding="utf-8") as f:
                json.dump(self.commands, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存指令目录失败: {e}")

    def _register_plugin_commands(self):
        """注册插件自己的管理命令"""
        
        @filter.command("指令列表")
        async def list_commands(self, event: AstrMessageEvent):
            """显示所有可用指令"""
            if not self.commands:
                yield event.plain_result("当前没有可用的指令")
                return
            
            message = "可用指令:\n"
            for cmd_name, cmd_data in self.commands.items():
                message += f"/{cmd_name} - {cmd_data['description']}\n"
            
            yield event.plain_result(message)

        @filter.command("添加指令")
        async def add_command(self, event: AstrMessageEvent, command_name: str, description: str, usage: str = ""):
            """添加一个新指令到目录
            用法: /添加指令 指令名 "描述" [用法示例]
            """
            if command_name in self.commands:
                yield event.plain_result(f"指令 /{command_name} 已存在")
                return
            
            self.commands[command_name] = {
                "description": description,
                "usage": usage,
                "added_by": event.get_sender_name(),
                "timestamp": int(time.time())
            }
            self._save_commands()
            
            yield event.plain_result(f"已成功添加指令 /{command_name}")

        @filter.command("删除指令")
        async def remove_command(self, event: AstrMessageEvent, command_name: str):
            """从目录中删除一个指令"""
            if command_name not in self.commands:
                yield event.plain_result(f"指令 /{command_name} 不存在")
                return
                
            del self.commands[command_name]
            self._save_commands()
            
            yield event.plain_result(f"已删除指令 /{command_name}")

        @filter.command("指令详情")
        async def command_detail(self, event: AstrMessageEvent, command_name: str):
            """查看指令的详细信息"""
            if command_name not in self.commands:
                yield event.plain_result(f"指令 /{command_name} 不存在")
                return
                
            cmd_data = self.commands[command_name]
            detail = (
                f"指令: /{command_name}\n"
                f"描述: {cmd_data['description']}\n"
                f"用法: {cmd_data['usage'] or '无'}\n"
                f"添加者: {cmd_data['added_by']}\n"
                f"添加时间: {time.strftime('%Y-%m-%d %H:%M', time.localtime(cmd_data['timestamp']))}"
            )
            
            yield event.plain_result(detail)

    async def terminate(self):
        """插件卸载时调用"""
        logger.info("指令目录插件正在卸载...")