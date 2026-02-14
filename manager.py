from __future__ import annotations

import asyncio
import json
import google.generativeai as genai

from agent import History, Culinary, Culture, Architecture, Planner, FinalTour
from agent import (
    ARCHITECTURE_AGENT_INSTRUCTIONS,
    CULINARY_AGENT_INSTRUCTIONS,
    CULTURE_AGENT_INSTRUCTIONS,
    HISTORY_AGENT_INSTRUCTIONS,
    ORCHESTRATOR_INSTRUCTIONS,
    PLANNER_INSTRUCTIONS
)
from printer import Printer

class TourManager:
    """
    Orchestrates the full flow using Gemini models
    """
    
    def __init__(self) -> None:
        self.printer = Printer()
        
        # Configure Gemini models - using the correct model name
        self.model = genai.GenerativeModel("gemini-2.5-flash")
        
    async def run(self, query: str, interests: list, duration: str, voice_style: str) -> str:
        self.printer.update_item("start", "Starting tour research...", is_done=True)
        
        # Get plan based on selected interests
        planner = await self._get_plan(query, interests, duration)
        
        # Initialize research results
        research_results = {}
        
        # Calculate word limits based on duration
        words_per_minute = 150
        total_words = int(duration) * words_per_minute
        words_per_section = total_words // len(interests) if interests else 0
        
        # Only research selected interests
        tasks = []
        
        if "Architecture" in interests:
            tasks.append(self._get_architecture(query, interests, words_per_section))
        
        if "History" in interests:
            tasks.append(self._get_history(query, interests, words_per_section))
        
        if "Culinary" in interests:
            tasks.append(self._get_culinary(query, interests, words_per_section))
        
        if "Culture" in interests:
            tasks.append(self._get_culture(query, interests, words_per_section))
        
        # Run tasks concurrently
        if tasks:
            results = await asyncio.gather(*tasks)
            for result in results:
                if isinstance(result, Architecture):
                    research_results["architecture"] = result
                elif isinstance(result, History):
                    research_results["history"] = result
                elif isinstance(result, Culinary):
                    research_results["culinary"] = result
                elif isinstance(result, Culture):
                    research_results["culture"] = result
        
        # Get final tour with only selected interests
        final_tour = await self._get_final_tour(
            query, 
            interests, 
            duration, 
            research_results,
            voice_style
        )
        
        self.printer.update_item("final_report", "", is_done=True)
        self.printer.end()

        # Build final tour content based on selected interests
        sections = []
        
        # Add selected interest sections without headers
        if "Architecture" in interests:
            sections.append(final_tour.architecture)
        if "History" in interests:
            sections.append(final_tour.history)
        if "Culture" in interests:
            sections.append(final_tour.culture)
        if "Culinary" in interests:
            sections.append(final_tour.culinary)
        
        # Format final tour with natural transitions
        final = ""
        for i, content in enumerate(sections):
            if i > 0:
                final += "\n\n"  # Add spacing between sections
            final += content
            
        return final
        
    async def _get_plan(self, query: str, interests: list, duration: str) -> Planner:
        self.printer.update_item("Planner", "Planning your personalized tour...")
        
        prompt = f"""Query: {query}
Interests: {', '.join(interests)}
Duration: {duration} minutes

{PLANNER_INSTRUCTIONS}

Return a valid JSON object with the time allocations."""

        response = self.model.generate_content(prompt)
        
        try:
            # Clean the response to get valid JSON
            text = response.text
            # Remove markdown code blocks if present
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            plan_data = json.loads(text)
            planner = Planner(**plan_data)
            
            self.printer.update_item(
                "Planner",
                "Completed planning",
                is_done=True,
            )
            return planner
        except Exception as e:
            self.printer.update_item(
                "Planner",
                f"Error in planning: {str(e)}",
                is_done=True,
            )
            # Return default plan
            duration_float = float(duration)
            return Planner(
                introduction=1.5,
                architecture=duration_float * 0.3 if "Architecture" in interests else 1.0,
                history=duration_float * 0.3 if "History" in interests else 1.0,
                culture=duration_float * 0.2 if "Culture" in interests else 1.0,
                culinary=duration_float * 0.2 if "Culinary" in interests else 1.0,
                conclusion=1.5
            )
    
    async def _get_history(self, query: str, interests: list, word_limit: int) -> History:
        self.printer.update_item("History", "Researching historical highlights...")
        
        prompt = f"""{HISTORY_AGENT_INSTRUCTIONS}

Query: {query}
Interests: {', '.join(interests)}
Word Limit: {word_limit} - {word_limit + 20}

Instructions: Create engaging historical content for an audio tour. Focus on interesting stories and personal connections. Make it conversational and include specific details that would be interesting to hear while walking. Include specific locations and landmarks where possible. The content should be approximately {word_limit} words when spoken at a natural pace.

Provide only the historical content without any headings or formatting."""

        response = self.model.generate_content(prompt)
        
        self.printer.update_item(
            "History",
            "Completed history research",
            is_done=True,
        )
        return History(output=response.text)

    async def _get_architecture(self, query: str, interests: list, word_limit: int) -> Architecture:
        self.printer.update_item("Architecture", "Exploring architectural wonders...")
        
        prompt = f"""{ARCHITECTURE_AGENT_INSTRUCTIONS}

Query: {query}
Interests: {', '.join(interests)}
Word Limit: {word_limit} - {word_limit + 20}

Instructions: Create engaging architectural content for an audio tour. Focus on visual descriptions and interesting design details. Make it conversational and include specific buildings and their unique features. Describe what visitors should look for and why it matters. The content should be approximately {word_limit} words when spoken at a natural pace.

Provide only the architectural content without any headings or formatting."""

        response = self.model.generate_content(prompt)
        
        self.printer.update_item(
            "Architecture",
            "Completed architecture research",
            is_done=True,
        )
        return Architecture(output=response.text)
    
    async def _get_culinary(self, query: str, interests: list, word_limit: int) -> Culinary:
        self.printer.update_item("Culinary", "Discovering local flavors...")
        
        prompt = f"""{CULINARY_AGENT_INSTRUCTIONS}

Query: {query}
Interests: {', '.join(interests)}
Word Limit: {word_limit} - {word_limit + 20}

Instructions: Create engaging culinary content for an audio tour. Focus on local specialties, food history, and interesting stories about restaurants and dishes. Make it conversational and include specific recommendations. Describe the flavors and cultural significance of the food. The content should be approximately {word_limit} words when spoken at a natural pace.

Provide only the culinary content without any headings or formatting."""

        response = self.model.generate_content(prompt)
        
        self.printer.update_item(
            "Culinary",
            "Completed culinary research",
            is_done=True,
        )
        return Culinary(output=response.text)
    
    async def _get_culture(self, query: str, interests: list, word_limit: int) -> Culture:
        self.printer.update_item("Culture", "Exploring cultural highlights...")
        
        prompt = f"""{CULTURE_AGENT_INSTRUCTIONS}

Query: {query}
Interests: {', '.join(interests)}
Word Limit: {word_limit} - {word_limit + 20}

Instructions: Create engaging cultural content for an audio tour. Focus on local traditions, arts, and community life. Make it conversational and include specific cultural venues and events. Describe the atmosphere and significance of cultural landmarks. The content should be approximately {word_limit} words when spoken at a natural pace.

Provide only the cultural content without any headings or formatting."""

        response = self.model.generate_content(prompt)
        
        self.printer.update_item(
            "Culture",
            "Completed culture research",
            is_done=True,
        )
        return Culture(output=response.text)
    
    async def _get_final_tour(self, query: str, interests: list, duration: float, 
                            research_results: dict, voice_style: str) -> FinalTour:
        self.printer.update_item("Final Tour", "Creating your personalized tour...")
        
        # Build content sections based on selected interests
        content_sections = []
        section_mapping = {
            "architecture": "Architecture",
            "history": "History", 
            "culture": "Culture",
            "culinary": "Culinary"
        }
        
        for key, section_name in section_mapping.items():
            if section_name in interests and key in research_results:
                content_sections.append(f"[{section_name} Section]\n{research_results[key].output}")
        
        # Calculate total words based on duration
        words_per_minute = 150
        total_words = int(duration) * words_per_minute
        
        # Create the prompt
        prompt = f"""{ORCHESTRATOR_INSTRUCTIONS}

Query: {query}
Selected Interests: {', '.join(interests)}
Total Tour Duration (in minutes): {duration}
Target Word Count: {total_words}
Voice Style: {voice_style}

Content Sections:
{chr(10).join(content_sections) if content_sections else "No content sections provided."}

Instructions: Create a natural, conversational audio tour that focuses only on the selected interests. 
Make it feel like a friendly guide walking alongside the visitor, sharing interesting stories and insights. 
Use natural transitions between topics and maintain an engaging but relaxed pace. 
Include specific locations and landmarks where possible. 
Add natural pauses and transitions as if walking between locations. 
Use phrases like 'as we walk', 'look to your left', 'notice how', etc. 
Make it interactive and engaging, as if the guide is actually there with the visitor. 
Start with a warm welcome and end with a natural closing thought. 
The total content should be approximately {total_words} words when spoken at a natural pace of 150 words per minute. 
This will ensure the tour lasts approximately {duration} minutes.

Provide the response in a valid JSON format with the following fields:
- introduction: The warm welcome and overview
- architecture: The architectural content (if selected, otherwise empty string)
- history: The historical content (if selected, otherwise empty string)
- culture: The cultural content (if selected, otherwise empty string)
- culinary: The culinary content (if selected, otherwise empty string)
- conclusion: The closing thoughts

Make sure all content is conversational and suitable for audio narration."""

        response = self.model.generate_content(prompt)
        
        try:
            # Clean the response to get valid JSON
            text = response.text
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            tour_data = json.loads(text)
            final_tour = FinalTour(**tour_data)
            
            self.printer.update_item(
                "Final Tour",
                "Completed Final Tour Guide Creation",
                is_done=True,
            )
            return final_tour
        except Exception as e:
            self.printer.update_item(
                "Final Tour",
                f"Error creating final tour: {str(e)}",
                is_done=True,
            )
            # Return a basic tour structure
            return FinalTour(
                introduction=f"Welcome to {query}! Let's explore this wonderful location together.",
                architecture=research_results.get("architecture", Architecture(output="")).output if "Architecture" in interests else "",
                history=research_results.get("history", History(output="")).output if "History" in interests else "",
                culture=research_results.get("culture", Culture(output="")).output if "Culture" in interests else "",
                culinary=research_results.get("culinary", Culinary(output="")).output if "Culinary" in interests else "",
                conclusion=f"Thank you for exploring {query} with us. Hope you enjoyed the tour!"
            )