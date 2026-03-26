import os
import time
import json
from typing import List, Dict
from anthropic import Anthropic
from duckduckgo_search import DDGS

class HeritageIntelligenceAgent:
    def __init__(self):
        # The agent securely accesses its brain via environment variables
        self.llm = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
        self.memory_db = [] # In production, this is a Vector DB (e.g., Pinecone)
        self.priority_keywords = [
            "archaeological site looted", 
            "UNESCO heritage damaged conflict",
            "museum destroyed airstrike"
        ]

    def observe(self) -> str:
        """Step 1: The agent autonomously searches for new intelligence."""
        print("[AGENT] Initiating OSINT Sweep...")
        raw_intelligence = ""
        try:
            with DDGS() as ddgs:
                for query in self.priority_keywords:
                    results = list(ddgs.news(f"{query} 2026", max_results=3))
                    for r in results:
                        raw_intelligence += f"Title: {r['title']}\nBody: {r['body']}\nSource: {r['source']}\n\n"
        except Exception as e:
            print(f"[AGENT] Observation interrupted: {e}")
            
        return raw_intelligence

    def decide(self, raw_data: str) -> List[Dict]:
        """Step 2: The agent reasons about the data, filtering out noise."""
        if not raw_data:
            return []
            
        print("[AGENT] Processing intelligence. Evaluating threat credibility...")
        
        system_prompt = """
        You are an autonomous Cultural Heritage Threat Analyst. 
        Analyze the raw news data. Discard general news. Identify ONLY explicit threats to physical cultural heritage.
        Verify if the threat is geographically and logically sound. 
        Output a strict JSON array of verified threats containing: 
        site_name, country, threat_level (CRITICAL/HIGH), summary, and recommended_diplomatic_action.
        """

        response = self.llm.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1000,
            system=system_prompt,
            messages=[{"role": "user", "content": raw_data}]
        )
        
        try:
            # The agent parses its own thoughts into structured data
            content = response.content[0].text
            json_str = content[content.find('['):content.rfind(']')+1]
            return json.loads(json_str)
        except Exception:
            print("[AGENT] Failed to structure thought output.")
            return []

    def act(self, threats: List[Dict]):
        """Step 3: The agent takes action based on its decisions."""
        if not threats:
            print("[AGENT] No actionable intelligence found in this cycle.")
            return

        for threat in threats:
            print(f"\n[!] CRITICAL INTELLIGENCE DETECTED: {threat.get('site_name')}")
            
            # Action A: Save to internal database
            self.memory_db.append(threat)
            
            # Action B: Generate Institutional Output
            sitrep = self.generate_sitrep(threat)
            print(f"--- GENERATED SITREP ---\n{sitrep}\n------------------------")
            
            # In a fully deployed system, Action C would be:
            # requests.post("https://api.linkedin.com/v2/ugcPosts", data=linkedin_draft)

    def generate_sitrep(self, threat: Dict) -> str:
        """Formats the data for institutional review."""
        return f"SITREP - {threat.get('country')}\nTARGET: {threat.get('site_name')}\nRISK: {threat.get('threat_level')}\nSUMMARY: {threat.get('summary')}\nACTION: {threat.get('recommended_diplomatic_action')}"

    def run_continuous_loop(self, interval_minutes=60):
        """The heartbeat of the super agent."""
        print("Starting Autonomous Heritage Agent...")
        while True:
            raw_data = self.observe()
            threats = self.decide(raw_data)
            self.act(threats)
            
            print(f"[AGENT] Cycle complete. Sleeping for {interval_minutes} minutes.")
            time.sleep(interval_minutes * 60)

# To deploy the agent:
if __name__ == "__main__":
    agent = HeritageIntelligenceAgent()
    # Runs once for demonstration. In production, use agent.run_continuous_loop()
    raw = agent.observe()
    actionable_threats = agent.decide(raw)
    agent.act(actionable_threats)