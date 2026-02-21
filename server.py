from mcp.server.fastmcp import FastMCP
import radon.complexity as cc
import radon.raw as raw
import radon.metrics as metrics
import json

# Initialize FastMCP server
mcp = FastMCP("Code Synesthesia")

@mcp.tool()
def analyze_code_metrics(code: str) -> str:
    """
    Analyzes Python code to calculate cyclomatic complexity, lines of code, and comment ratio.
    
    Args:
        code: The Python source code to analyze.
        
    Returns:
        A JSON string containing the calculated metrics.
    """
    try:
        # Calculate raw metrics (LOC, LLOC, SLOC, comments, etc.)
        raw_metrics = raw.analyze(code)
        
        # Calculate cyclomatic complexity
        complexity_blocks = cc.cc_visit(code)
        total_complexity = sum(block.complexity for block in complexity_blocks)
        avg_complexity = total_complexity / len(complexity_blocks) if complexity_blocks else 0
        
        # Calculate Halstead metrics and Maintainability Index
        mi = metrics.mi_visit(code, multi=False)
        
        # Calculate comment ratio
        comment_ratio = raw_metrics.comments / raw_metrics.loc if raw_metrics.loc > 0 else 0
        
        result = {
            "loc": raw_metrics.loc,
            "lloc": raw_metrics.lloc,
            "sloc": raw_metrics.sloc,
            "comments": raw_metrics.comments,
            "comment_ratio": round(comment_ratio, 2),
            "total_complexity": total_complexity,
            "average_complexity": round(avg_complexity, 2),
            "maintainability_index": round(mi, 2)
        }
        
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

@mcp.tool()
def generate_vibe_palette(metrics_json: str) -> str:
    """
    Maps code metrics to a theme color palette (hex codes).
    
    Args:
        metrics_json: A JSON string containing code metrics (from analyze_code_metrics).
        
    Returns:
        A JSON string containing the generated color palette and a description of the vibe.
    """
    try:
        metrics = json.loads(metrics_json)
        
        if "error" in metrics:
            return json.dumps({"error": "Cannot generate palette from invalid metrics."})
            
        avg_complexity = metrics.get("average_complexity", 0)
        maintainability = metrics.get("maintainability_index", 100)
        comment_ratio = metrics.get("comment_ratio", 0)
        
        # Determine the vibe based on metrics
        if avg_complexity > 10 or maintainability < 20:
            # High complexity, low maintainability -> Chaotic, intense
            vibe = "Chaotic Neon"
            palette = ["#FF0055", "#00FFCC", "#FFCC00", "#9900FF", "#111111"]
        elif avg_complexity > 5 or maintainability < 50:
            # Moderate complexity -> Energetic, vibrant
            vibe = "Vibrant Sunset"
            palette = ["#FF5E3A", "#FF9500", "#FFCC00", "#4CD964", "#5AC8FA"]
        elif comment_ratio > 0.2 and maintainability > 80:
            # Well-documented, highly maintainable -> Calm, structured
            vibe = "Zen Garden"
            palette = ["#E8F5E9", "#C8E6C9", "#A5D6A7", "#81C784", "#4CAF50"]
        elif maintainability > 70:
            # Good maintainability -> Clean, professional
            vibe = "Corporate Blue"
            palette = ["#E3F2FD", "#BBDEFB", "#90CAF9", "#64B5F6", "#2196F3"]
        else:
            # Default/Neutral
            vibe = "Neutral Gray"
            palette = ["#F5F5F5", "#E0E0E0", "#9E9E9E", "#616161", "#212121"]
            
        result = {
            "vibe": vibe,
            "palette": palette
        }
        
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

import random

@mcp.tool()
def generate_abstract_art(metrics_json: str, palette_json: str) -> str:
    """
    Generates a rich, procedural SVG artwork representing the code's structure.
    
    Args:
        metrics_json: A JSON string containing code metrics (from analyze_code_metrics).
        palette_json: A JSON string containing the color palette (from generate_vibe_palette).
        
    Returns:
        A string containing the generated SVG markup.
    """
    try:
        metrics = json.loads(metrics_json)
        palette_data = json.loads(palette_json)
        
        if "error" in metrics or "error" in palette_data:
            return "<svg width='400' height='400' xmlns='http://www.w3.org/2000/svg'><text x='50' y='200' fill='red'>Error generating art</text></svg>"
            
        palette = palette_data.get("palette", ["#000000"])
        vibe = palette_data.get("vibe", "Unknown")
        
        loc = metrics.get("loc", 100)
        avg_complexity = metrics.get("average_complexity", 1)
        maintainability = metrics.get("maintainability_index", 100)
        
        # SVG dimensions
        width = 800
        height = 600
        
        # Start SVG
        svg = f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">\n'
        
        # Background
        bg_color = palette[-1] if len(palette) > 0 else "#ffffff"
        svg += f'  <rect width="100%" height="100%" fill="{bg_color}" />\n'
        
        # Generate shapes based on metrics
        num_shapes = min(max(int(loc / 10), 10), 100) # 10 to 100 shapes based on LOC
        
        for i in range(num_shapes):
            color = random.choice(palette[:-1]) if len(palette) > 1 else palette[0]
            opacity = random.uniform(0.3, 0.8)
            
            if avg_complexity > 5:
                # High complexity -> Jagged polygons/lines
                points = []
                num_points = int(avg_complexity) + 3
                cx = random.randint(0, width)
                cy = random.randint(0, height)
                radius = random.randint(20, 150)
                
                for j in range(num_points):
                    angle = (j / num_points) * 2 * 3.14159
                    r = radius * random.uniform(0.5, 1.5)
                    x = cx + r * __import__('math').cos(angle)
                    y = cy + r * __import__('math').sin(angle)
                    points.append(f"{x},{y}")
                    
                points_str = " ".join(points)
                svg += f'  <polygon points="{points_str}" fill="{color}" opacity="{opacity}" />\n'
            elif maintainability > 70:
                # High maintainability -> Smooth circles/ellipses
                cx = random.randint(0, width)
                cy = random.randint(0, height)
                rx = random.randint(20, 100)
                ry = random.randint(20, 100) if random.random() > 0.5 else rx
                svg += f'  <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{color}" opacity="{opacity}" />\n'
            else:
                # Moderate -> Rectangles
                x = random.randint(0, width)
                y = random.randint(0, height)
                w = random.randint(20, 150)
                h = random.randint(20, 150)
                rx = random.randint(0, 20) # Rounded corners
                svg += f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{color}" opacity="{opacity}" />\n'
                
        # Add title/vibe text
        text_color = palette[0] if len(palette) > 0 else "#000000"
        svg += f'  <text x="20" y="40" font-family="monospace" font-size="24" fill="{text_color}" font-weight="bold">Vibe: {vibe}</text>\n'
        svg += f'  <text x="20" y="70" font-family="monospace" font-size="16" fill="{text_color}">Complexity: {avg_complexity} | MI: {maintainability}</text>\n'
        
        svg += '</svg>'
        
        return svg
    except Exception as e:
        return f"<svg width='400' height='400' xmlns='http://www.w3.org/2000/svg'><text x='50' y='200' fill='red'>Error: {str(e)}</text></svg>"

@mcp.prompt()
def vibe_check(code: str) -> str:
    """
    A prompt that instructs Copilot to run a vibe check on the provided code.
    
    Args:
        code: The source code to analyze.
        
    Returns:
        A prompt string for Copilot.
    """
    return f"""
    Please perform a "Vibe Check" on the following code:
    
    ```python
    {code}
    ```
    
    Instructions:
    1. Use the `analyze_code_metrics` tool to calculate the metrics for this code.
    2. Pass the resulting JSON to the `generate_vibe_palette` tool to get the color palette and vibe description.
    3. Pass both the metrics JSON and the palette JSON to the `generate_abstract_art` tool to generate an SVG artwork.
    4. Present the final results to the user in a creative, poetic way. Describe the "mood" or "vibe" of the code based on the metrics and the generated palette.
    5. Display the generated SVG artwork using a markdown code block with the `xml` or `svg` language tag so the user can see it.
    6. IMPORTANT: If the environment supports rendering SVG directly in the chat (like GitHub Copilot Chat), please render the SVG visually instead of just showing the code block.
    """

if __name__ == "__main__":
    mcp.run()
