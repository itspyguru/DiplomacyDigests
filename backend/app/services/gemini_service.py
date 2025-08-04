import google.generativeai as genai
import logging
import re
from typing import List
from app.core.config import settings

class GeminiService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-pro')
    
    async def generate_hashtags(self, caption: str, max_hashtags: int = 15) -> List[str]:
        """Generate relevant hashtags based on video caption"""
        try:
            prompt = f"""
            Analyze this video caption and generate relevant hashtags for Instagram:
            
            Caption: "{caption}"
            
            Requirements:
            - Generate {max_hashtags} relevant hashtags
            - Mix popular and niche hashtags
            - Include content-specific hashtags
            - Use proper hashtag format (#hashtag)
            - Focus on engagement and discoverability
            - Consider trends and popular categories
            - Return only the hashtags, one per line
            
            Generated hashtags:
            """
            
            response = await self._generate_content_async(prompt)
            hashtags = self._parse_hashtags(response)
            
            # Limit to max_hashtags
            hashtags = hashtags[:max_hashtags]
            
            self.logger.info(f"Generated {len(hashtags)} hashtags for caption")
            return hashtags
            
        except Exception as e:
            self.logger.error(f"Failed to generate hashtags: {e}")
            # Return fallback hashtags
            return self._get_fallback_hashtags()
    
    async def enhance_caption(self, original_caption: str) -> str:
        """Enhance the original caption for better engagement"""
        try:
            prompt = f"""
            Enhance this video caption for Instagram to improve engagement:
            
            Original caption: "{original_caption}"
            
            Requirements:
            - Keep the original meaning and tone
            - Make it more engaging and Instagram-friendly
            - Add appropriate emojis
            - Keep it concise but impactful
            - Don't add hashtags (they will be added separately)
            - Maximum 2-3 sentences
            
            Enhanced caption:
            """
            
            response = await self._generate_content_async(prompt)
            enhanced = response.strip()
            
            # Clean up the response
            enhanced = re.sub(r'^["\']|["\']$', '', enhanced)  # Remove quotes
            enhanced = re.sub(r'\n+', ' ', enhanced)  # Replace newlines with spaces
            
            self.logger.info("Caption enhanced successfully")
            return enhanced if enhanced else original_caption
            
        except Exception as e:
            self.logger.error(f"Failed to enhance caption: {e}")
            return original_caption
    
    async def analyze_content_sentiment(self, caption: str) -> dict:
        """Analyze content sentiment and suggest posting strategy"""
        try:
            prompt = f"""
            Analyze this video caption for sentiment and content strategy:
            
            Caption: "{caption}"
            
            Provide analysis in this format:
            Sentiment: [positive/neutral/negative]
            Content Type: [educational/entertainment/promotional/personal/other]
            Best Posting Time: [morning/afternoon/evening/night]
            Target Audience: [description]
            Engagement Prediction: [high/medium/low]
            
            Analysis:
            """
            
            response = await self._generate_content_async(prompt)
            analysis = self._parse_content_analysis(response)
            
            self.logger.info("Content analysis completed")
            return analysis
            
        except Exception as e:
            self.logger.error(f"Failed to analyze content: {e}")
            return {
                "sentiment": "neutral",
                "content_type": "general",
                "best_posting_time": "afternoon",
                "target_audience": "general audience",
                "engagement_prediction": "medium"
            }
    
    async def _generate_content_async(self, prompt: str) -> str:
        """Generate content using Gemini model asynchronously"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"Gemini API error: {e}")
            raise
    
    def _parse_hashtags(self, response: str) -> List[str]:
        """Parse hashtags from Gemini response"""
        hashtags = []
        lines = response.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            # Extract hashtags from line
            found_hashtags = re.findall(r'#\w+', line)
            hashtags.extend(found_hashtags)
            
            # If line doesn't have # but looks like a hashtag, add #
            if not found_hashtags and line and not line.startswith('#'):
                # Remove any non-alphanumeric characters except underscores
                clean_tag = re.sub(r'[^a-zA-Z0-9_]', '', line)
                if clean_tag and len(clean_tag) > 1:
                    hashtags.append(f'#{clean_tag}')
        
        # Remove duplicates while preserving order
        seen = set()
        unique_hashtags = []
        for hashtag in hashtags:
            hashtag_lower = hashtag.lower()
            if hashtag_lower not in seen:
                seen.add(hashtag_lower)
                unique_hashtags.append(hashtag)
        
        return unique_hashtags
    
    def _parse_content_analysis(self, response: str) -> dict:
        """Parse content analysis from Gemini response"""
        analysis = {
            "sentiment": "neutral",
            "content_type": "general",
            "best_posting_time": "afternoon",
            "target_audience": "general audience",
            "engagement_prediction": "medium"
        }
        
        lines = response.strip().split('\n')
        for line in lines:
            line = line.strip().lower()
            if line.startswith('sentiment:'):
                analysis["sentiment"] = line.split(':', 1)[1].strip()
            elif line.startswith('content type:'):
                analysis["content_type"] = line.split(':', 1)[1].strip()
            elif line.startswith('best posting time:'):
                analysis["best_posting_time"] = line.split(':', 1)[1].strip()
            elif line.startswith('target audience:'):
                analysis["target_audience"] = line.split(':', 1)[1].strip()
            elif line.startswith('engagement prediction:'):
                analysis["engagement_prediction"] = line.split(':', 1)[1].strip()
        
        return analysis
    
    def _get_fallback_hashtags(self) -> List[str]:
        """Return fallback hashtags when AI generation fails"""
        return [
            "#video",
            "#content",
            "#viral",
            "#trending",
            "#instagram",
            "#reels",
            "#explore",
            "#followme",
            "#like4like",
            "#instagood"
        ]