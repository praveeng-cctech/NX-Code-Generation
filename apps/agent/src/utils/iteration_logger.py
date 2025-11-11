"""Utility to log all iterations to output files."""

import os
from datetime import datetime
from pathlib import Path


class IterationLogger:
    """Logs code generation iterations to files."""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.session_file = self.output_dir / f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        self._init_session_file()
    
    def _init_session_file(self):
        """Initialize the session file with header."""
        with open(self.session_file, "w", encoding="utf-8") as f:
            f.write(f"# Code Generation Session\n\n")
            f.write(f"**Started**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("---\n\n")
    
    def log_iteration(self, iteration: int, action: str, details: dict):
        """Log an iteration step."""
        with open(self.session_file, "a", encoding="utf-8") as f:
            f.write(f"\n## Iteration {iteration} - {action}\n\n")
            f.write(f"**Timestamp**: {datetime.now().strftime('%H:%M:%S')}\n\n")
            
            for key, value in details.items():
                f.write(f"**{key}**: {value}\n\n")
    
    def log_code_generation(self, iteration: int, plan: str, context_notes: list, response: str):
        """Log a code generation attempt."""
        with open(self.session_file, "a", encoding="utf-8") as f:
            f.write(f"\n## Iteration {iteration} - Code Generation\n\n")
            f.write(f"**Timestamp**: {datetime.now().strftime('%H:%M:%S')}\n\n")
            
            f.write(f"### Plan Strategy\n```\n{plan}\n```\n\n")
            
            if context_notes:
                f.write(f"### Context Notes\n")
                for note in context_notes[-5:]:  # Last 5 notes
                    f.write(f"- {note}\n")
                f.write("\n")
            
            f.write(f"### LLM Response\n```\n{response[:500]}...\n```\n\n")
    
    def log_code_extraction(self, iteration: int, code_obj, success: bool):
        """Log code extraction result."""
        with open(self.session_file, "a", encoding="utf-8") as f:
            f.write(f"\n## Iteration {iteration} - Code Extraction\n\n")
            f.write(f"**Timestamp**: {datetime.now().strftime('%H:%M:%S')}\n\n")
            f.write(f"**Success**: {success}\n\n")
            
            if success and code_obj:
                f.write(f"**Class Name**: {code_obj.class_name}\n")
                f.write(f"**Methods**: {', '.join(code_obj.methods)}\n")
                f.write(f"**Dependencies**: {', '.join(code_obj.dependencies)}\n\n")
                f.write(f"### Generated Code\n```csharp\n{code_obj.code}\n```\n\n")
            else:
                f.write("⚠️ Code extraction failed\n\n")
    
    def log_tool_call(self, iteration: int, tool_name: str, tool_args: dict, tool_result: str):
        """Log tool calls and their responses."""
        with open(self.session_file, "a", encoding="utf-8") as f:
            f.write(f"\n### 🔧 Tool Call: {tool_name}\n\n")
            f.write(f"**Iteration**: {iteration}\n\n")
            f.write(f"**Timestamp**: {datetime.now().strftime('%H:%M:%S')}\n\n")
            
            if tool_args:
                f.write(f"**Arguments**:\n")
                for key, value in tool_args.items():
                    # Truncate long values
                    val_str = str(value)
                    if len(val_str) > 200:
                        val_str = val_str[:200] + "..."
                    f.write(f"- {key}: `{val_str}`\n")
                f.write("\n")
            
            f.write(f"**Response**:\n```\n{tool_result}\n```\n\n")
    
    def log_review(self, review_count: int, approved: bool, issues: list, suggestions: list):
        """Log code review results."""
        with open(self.session_file, "a", encoding="utf-8") as f:
            f.write(f"\n## Review #{review_count}\n\n")
            f.write(f"**Timestamp**: {datetime.now().strftime('%H:%M:%S')}\n\n")
            f.write(f"**Status**: {'✅ APPROVED' if approved else '❌ NEEDS REVISION'}\n\n")
            
            if issues:
                f.write(f"### Issues ({len(issues)})\n")
                for i, issue in enumerate(issues, 1):
                    f.write(f"{i}. {issue}\n")
                f.write("\n")
            
            if suggestions:
                f.write(f"### Suggestions ({len(suggestions)})\n")
                for i, suggestion in enumerate(suggestions, 1):
                    f.write(f"{i}. {suggestion}\n")
                f.write("\n")
    
    def log_final_result(self, success: bool, message: str):
        """Log final result."""
        with open(self.session_file, "a", encoding="utf-8") as f:
            f.write(f"\n---\n\n")
            f.write(f"## Final Result\n\n")
            f.write(f"**Timestamp**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**Success**: {success}\n\n")
            f.write(f"{message}\n")
        
        print(f"\n📝 Session log saved to: {self.session_file}")


# Global logger instance
_logger = None

def get_logger():
    """Get or create the global logger instance."""
    global _logger
    if _logger is None:
        _logger = IterationLogger()
    return _logger
