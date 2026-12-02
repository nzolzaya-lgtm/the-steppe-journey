"""Steppe Journey - Text-Based Adventure Game.

A web-based adventure game exploring the Mongolian steppe with WASD movement,
horse mechanics, and chapter-based storytelling.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import json
import random
import time

# Page config
st.set_page_config(
    page_title="The Steppe Journey",
    page_icon="🐎",
    layout="wide",
)

# Custom CSS for the game
st.markdown("""
    <style>
    /* Game container */
    .game-container {
        width: 100%;
        max-width: 800px;
        margin: 0 auto;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    /* Map area */
    #game-map {
        width: 100%;
        height: 500px;
        background: linear-gradient(135deg, #2c5aa0 0%, #8b9dc3 35%, #e8f0fe 60%, #f5f0e7 100%);
        border-radius: 8px;
        border: 2px solid #5a7a9d;
        position: relative;
        overflow: hidden;
        margin: 20px 0;
    }
    
    /* Player character */
    .player {
        width: 30px;
        height: 30px;
        background: #e74c3c;
        position: absolute;
        width: 40px;
        height: 40px;
        border-radius: 50%;
        border: 3px solid #c0392b;
        z-index: 100;
        cursor: pointer;
        box-shadow: 0 0 10px rgba(231, 76, 60, 0.5);
        animation: pulse 1s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { box-shadow: 0 0 10px rgba(231, 76, 60, 0.5); }
        50% { box-shadow: 0 0 20px rgba(231, 76, 60, 0.8); }
    }
    
    /* Yurt */
    .yurt {
        width: 40px;
        height: 30px;
        background: #f39c12;
        position: absolute;
        border: 2px solid #d68910;
        border-radius: 0 0 5px 5px;
        z-index: 10;
    }
    
    /* Horse */
    .horse {
        width: 40px;
        height: 30px;
        background: #2c3e50;
        position: absolute;
        border: 2px solid #1a252f;
        z-index: 20;
        border-radius: 50% 50% 10px 10px;
    }
    
    /* River */
    .river {
        position: absolute;
        top: 30%;
        left: 5%;
        right: 5%;
        height: 8px;
        background: #3498db;
        border-radius: 4px;
        z-index: 5;
    }
    
    /* Controls */
    .controls {
        background: #2c3e50;
        padding: 10px 20px;
        border-radius: 8px;
        margin: 20px 0;
    }
    
    .control-key {
        display: inline-block;
        background: #e74c3c;
        color: white;
        padding: 5px 10px;
        margin: 0 5px;
        border-radius: 4px;
        font-weight: bold;
        min-width: 40px;
        text-align: center;
    }
    
    /* UI panels */
    .panel {
        background: #ecf0f1;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
        min-height: 80px;
    }
    
    .chapter-label {
        color: #2c3e50;
        font-size: 0.8em;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 10px;
    }
    
    .story-heading {
        color: #2c3e50;
        font-size: 1.2em;
        margin: 5px 0;
    }
    
    .story-text {
        color: #5d6d7e;
        font-size: 0.9em;
        line-height: 1.4;
    }
    
    /* Feature list */
    .feature-list {
        list-style: none;
        padding: 0;
    }
    
    .feature-list li {
        background: #fff;
        margin: 8px 0;
        padding: 10px 15px;
        border-radius: 6px;
        border-left: 4px solid #e74c3c;
    }
    
    /* CTA button */
    .cta-btn {
        background: #f39c12;
        color: #2c3e50;
        border: none;
        padding: 12px 24px;
        font-size: 1.1em;
        font-weight: bold;
        border-radius: 6px;
        cursor: pointer;
        width: 100%;
        margin: 10px 0;
    }
    
    .cta-btn:hover {
        background: #e67e22;
    }
    
    /* Progress */
    .progress-counter {
        background: #2c3e50;
        color: white;
        padding: 8px 16px;
        border-radius: 20px;
        font-weight: bold;
    }
    
    /* Modal */
    .modal {
        display: none;
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.8);
        color: white;
        justify-content: center;
        align-items: center;
        z-index: 1000;
    }
    
    .modal-content {
        background: #2c3e50;
        padding: 20px 40px;
        border-radius: 8px;
        text-align: center;
        max-width: 500px;
    }
    
    .hide-modal {
        position: absolute;
        top: 10px;
        right: 20px;
        color: #e74c3c;
        font-size: 1.5em;
        cursor: pointer;
    }
    </style>
    """, unsafe_allow_html=True)


def main():
    """Main game function."""
    # Initialize session state
    if 'game_state' not in st.session_state:
        st.session_state.game_state = {
            'chapter': 'intro',
            'step': 0,
            'x': 40,
            'y': 40,
            'has_horse': False,
            'inventory': [],
            'completed_steps': []
        }
    
    gs = st.session_state.game_state
    
    # Header
    st.markdown("""
        <div style="
            background: #1a332a;
            padding: 20px;
            border-radius: 0 0 8px 8px;
            color: white;
            margin-bottom: 20px;
        ">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div style="font-size: 1.2em; font-weight: bold;">THE STEPPE JOURNEY</div>
                <div style="font-size: 0.8em;">Chapter I: The Courier's First Journey</div>
            </div>
            <div style="margin-top: 10px; display: flex; gap: 10px;">
                <span>Saved on this device</span>
                <span style="background: #34495e; color: white; padding: 2px 8px; border-radius: 10px; font-size: 0.7em; margin-left: 5px;">MH</span>
                <span>Journal [J]</span>
                <span>Map [M]</span>
                <span>?</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Main game area
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        st.markdown("""
            <div id="game-map" style="position: relative; margin: 20px 0;">
                <!-- River -->
                <div class="river"></div>
                
                <!-- Player -->
                <div class="player" id="player" 
                     style="left: {{x}}px; top: {{y}}px;">
                    <div style="width: 0; height: 0; border-left: 20px solid transparent; 
                                border-right: 20px solid transparent; 
                                border-bottom: 25px solid #c0392b;
                                position: absolute; top: 50%; left: 50%; margin-left: -10px; margin-top: -12.5px;">
                    </div>
                    <div style="position: absolute; width: 0; height: 0; border-left: 15px solid transparent; 
                                border-right: 15px solid transparent; 
                                border-bottom: 20px solid #e74c3c;
                                position: absolute; top: 60%; left: 50%; margin-left: -7.5px; margin-top: -10px;">
                    </div>
                </div>
                
                <!-- Yurts -->
                {{yurts_html}}
                
                <!-- Horse -->
                {{horse_html}}
            </div>
        """, unsafe_allow_html=True)
        
        # Features list
        st.markdown("### Features")
        st.markdown("""
            <ul class="feature-list">
                <li>🏕️ Explore the camps - Discover hidden yurts and meet nomadic families</li>
                <li>🐎 Saddle your horse - Mount your trusted companion for faster travel</li>
                <li>📖 Follow the story - Unfold three small journeys across the open world</li>
            </ul>
        """, unsafe_allow_html=True)
        
        # Controls
        st.markdown("### Controls")
        st.markdown("""
            <div class="controls">
                <span class="control-key">W</span> Move North&nbsp;&nbsp;
                <span class="control-key">A</span> Move West&nbsp;&nbsp;
                <span class="control-key">S</span> Move South&nbsp;&nbsp;
                <span class="control-key">D</span> Move East&nbsp;&nbsp;
                <br>
                <span class="control-key">E</span> Talk / Collect&nbsp;&nbsp;
                <span class="control-key">R</span> Ride / Dismount&nbsp;&nbsp;
                <span class="control-key">P</span> Pause
            </div>
        """, unsafe_allow_html=True)
    
    with col_right:
        # Story panel
        st.markdown("### Story")
        
        # Chapter display
        st.markdown(f"""
            <div class="chapter-label">CHAPTER I</div>
            <div class="story-heading" id="story-heading">The Courier's First Journey</div>
            <div class="story-text" id="story-text">
                One traveler. A trusted horse. Three small journeys across a wide-open world.
            </div>
        """, unsafe_allow_html=True)
        
        # Progress counter
        completed = len(gs.get('completed_steps', []))
        st.markdown(f"""
            <div class="progress-counter">
                {completed}/3 Journeys Completed
            </div>
        """, unsafe_allow_html=True)
        
        # CTA Button
        if st.button("Begin the Journey", help="Start your first journey across the steppe"):
            start_journey()
        
        # Footer note
        st.markdown("""
            <div style="margin-top: 20px; font-size: 0.8em; color: #7f8c8d;">
                Original fictional missions, inspired by the Mongolian steppe. Not a historical reconstruction.
            </div>
        """, unsafe_allow_html=True)
    
    # Handle journey steps
    if gs['chapter'] == 'intro':
        show_intro()
    elif gs['chapter'] == 'journey_1':
        show_journey(1)
    elif gs['chapter'] == 'journey_2':
        show_journey(2)
    elif gs['chapter'] == 'journey_3':
        show_journey(3)


def start_journey():
    """Start the first journey."""
    gs = st.session_state.game_state
    gs['chapter'] = 'journey_1'
    gs['step'] = 0
    gs['completed_steps'] = []
    st.rerun()


def show_intro():
    """Show the introduction chapter."""
    st.markdown("""
        <div class="story-heading">The Courier's First Journey</div>
        <div class="story-text">
            The steppe stretches endlessly before you. The wind carries whispers of 
            distant yurts. You are a courier with your first mission - deliver a message 
            to the next camp over the horizon.
        </div>
        
        <button class="cta-btn" onclick="startJourney()">Begin the Journey</button>
    """, unsafe_allow_html=True)


def show_journey(step_num):
    """Show a specific journey step."""
    gs = st.session_state.game_state
    
    journeys = [
        {
            'heading': 'First Steps',
            'text': 'You begin your journey at dawn. The grass is still dewy as you 
                     set off toward the first camp. Your horse nuzzles your hand, ready 
                     for the road ahead.',
            'features': ['Learn to navigate the vast landscape', 'Find your first yurt', 'Deliver the message']
        },
        {
            'heading': 'The River Crossing',
            'text': 'Halfway to your destination, you come upon a winding river. The 
                     water glints in the sunlight. You must decide: ford the river with 
                     your horse, or find a bridge further upstream?',
            'features': ['Cross the river on horseback', 'Search for a safe crossing', 'Check your horse\'s stamina']
        },
        {
            'heading': 'The Final Delivery',
            'text': 'You reach the third camp as the sun sets over the steppe. The 
                     elders welcome you and receive your message. Your first journey is 
                     complete, and you have earned the respect of the nomadic people.',
            'features': ['Complete your first delivery', 'Earn your first reward', 'Unlock the next chapter']
        }
    ]
    
    j = journeys[step_num - 1]
    
    st.markdown(f"""
        <div class="chapter-label">CHAPTER I</div>
        <div class="story-heading" id="story-heading">{j['heading']}</div>
        <div class="story-text" id="story-text">{j['text']}</div>
    """, unsafe_allow_html=True)
    
    if st.button("Continue Journey", key=f"continue_{step_num}"):
        gs['completed_steps'].append(step_num)
        if step_num < 3:
            gs['chapter'] = f'journey_{step_num + 1}'
            gs['step'] += 1
            st.rerun()
        else:
            gs['chapter'] = 'complete'
            st.rerun()


if __name__ == "__main__":
    main()