from typing import Any, Dict, Set, Tuple
import streamlit as st

class Printer:
    """
    Simple wrapper to stream status updates for Streamlit.
    """
    
    def __init__(self) -> None:
        self.items: Dict[str, Tuple[str, bool]] = {}
        self.hide_done_ids: Set[str] = set()
        self.status_placeholder = st.empty()
        
    def end(self) -> None:
        self.status_placeholder.empty()
        
    def hide_done_checkmark(self, item_id: str) -> None:
        self.hide_done_ids.add(item_id)
        
    def update_item(self, item_id: str, content: str, is_done: bool = False, hide_checkmark: bool = False) -> None:
        self.items[item_id] = (content, is_done)
        if hide_checkmark:
            self.hide_done_ids.add(item_id)
        self.flush()
        
    def mark_item_done(self, item_id: str) -> None:
        if item_id in self.items:
            self.items[item_id] = (self.items[item_id][0], True)
        self.flush()
        
    def flush(self) -> None:
        """Display current status in Streamlit"""
        status_text = ""
        for item_id, (content, is_done) in self.items.items():
            if is_done:
                if item_id not in self.hide_done_ids:
                    status_text += f"✅ {content}\n"
                else:
                    status_text += f"{content}\n"
            else:
                status_text += f"⏳ {content}\n"
        
        if status_text:
            self.status_placeholder.info(status_text)