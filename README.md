# AI Project Planner

A multi-agent project planning assistant built with Google ADK and Python.
Just insert a plan description and the tool will generate an easy to follow plan.

## Requirements

- Python 3.11+
- Google ADK 2.14.1
- Access to the University Lehmus AI API (University network or VPN)

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`.
4. Set `LEHMUS_API_KEY` and confirm `LEHMUS_MODEL` with the model ID available to your API key.
5. Run:

   ```bash
   python main.py
   ```
