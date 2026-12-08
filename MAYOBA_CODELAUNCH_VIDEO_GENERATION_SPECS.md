# MAYOBA CODELAUNCH 130 - AI VIDEO GENERATION ENGINE
## Complete Lesson Specifications for Automated Video Production

---

**Version:** 1.0  
**Total Lessons:** 130  
**Current Document Status:** Lessons 1-2 (Expandable to all 130)  
**Purpose:** AI-driven video generation for multi-modal learning  
**Source:** Mayoba CodeLaunch Lesson Manuscripts v1.0

---

## TABLE OF CONTENTS

1. [System Architecture Overview](#system-architecture-overview)
2. [Learner Profile System](#learner-profile-system)
3. [Teaching Style Matrix](#teaching-style-matrix)
4. [Lesson 1: How the Web Works, VS Code, Files & Terminal](#lesson-1)
5. [Lesson 2: HTML Structure, Elements & Nesting](#lesson-2)
6. [Asset Generation Guidelines](#asset-generation-guidelines)
7. [Quality Assurance Standards](#quality-assurance-standards)

---

## SYSTEM ARCHITECTURE OVERVIEW

### Core Components

```yaml
ENGINE_ARCHITECTURE:
  input_processing:
    - manuscript_parser: "Extracts structured content from DOCX"
    - content_enricher: "Adds examples, visuals, analogies"
    - concept_mapper: "Links to previous/future lessons"
  
  personalization_engine:
    - learner_profiler: "Analyzes user learning preferences"
    - difficulty_adjuster: "Scales complexity appropriately"
    - pace_controller: "Adapts speed to learner needs"
  
  content_generation:
    - visual_generator: "Creates diagrams, animations, code highlights"
    - audio_synthesizer: "Generates narration with proper emphasis"
    - interaction_builder: "Embeds quizzes, exercises, checkpoints"
  
  video_assembly:
    - timeline_constructor: "Arranges all elements chronologically"
    - renderer: "Produces final video files"
    - quality_checker: "Validates output meets standards"
  
  delivery_system:
    - adaptive_streamer: "Delivers appropriate version to learner"
    - progress_tracker: "Monitors completion and engagement"
    - feedback_loop: "Collects data for improvement"
```

---

## LEARNER PROFILE SYSTEM

### Primary Learning Styles

```yaml
LEARNING_STYLES:
  
  visual_learner:
    characteristics:
      - prefers_seeing: "diagrams, charts, animations"
      - processes_spatially: "color coding, visual organization"
      - remembers_through: "mental images, visual patterns"
    
    video_adaptations:
      emphasis_on:
        - animated_diagrams: "70% of concept explanation"
        - color_coded_examples: "consistent color meaning"
        - side_by_side_comparisons: "before/after, right/wrong"
        - visual_metaphors: "abstract concepts as images"
      
      minimize:
        - long_verbal_explanations: "keep under 30 seconds"
        - static_text_walls: "always animate or illustrate"
      
      pacing:
        - pause_on_diagrams: "3-5 seconds for processing"
        - smooth_transitions: "fade, not cut"
        - progressive_disclosure: "build complexity visually"
  
  auditory_learner:
    characteristics:
      - prefers_hearing: "explanations, discussions, stories"
      - processes_verbally: "talking through problems"
      - remembers_through: "rhythm, repetition, verbal patterns"
    
    video_adaptations:
      emphasis_on:
        - detailed_narration: "80% of content delivery"
        - verbal_analogies: "relate to familiar concepts"
        - conversational_tone: "like a friend explaining"
        - strategic_repetition: "key concepts stated 3 times"
      
      minimize:
        - complex_visuals: "simple supporting graphics only"
        - silent_demonstrations: "always verbally annotate"
      
      pacing:
        - natural_pauses: "allow mental processing"
        - varied_vocal_tone: "maintain engagement"
        - question_rhythm: "rhetorical questions for reflection"
  
  kinesthetic_learner:
    characteristics:
      - prefers_doing: "hands-on practice, building"
      - processes_through_action: "trial and error"
      - remembers_through: "muscle memory, physical experience"
    
    video_adaptations:
      emphasis_on:
        - immediate_practice: "60% of time on doing"
        - step_by_step_actions: "one move at a time"
        - pause_and_do_prompts: "frequent action breaks"
        - real_builds: "not just watching, actually creating"
      
      minimize:
        - passive_watching: "max 2 minutes without action"
        - theory_without_application: "always show why by doing"
      
      pacing:
        - action_oriented: "quick intro, fast to practice"
        - frequent_checkpoints: "did you do it? good, next!"
        - challenge_based: "gamified progress"
  
  reading_writing_learner:
    characteristics:
      - prefers_text: "written instructions, documentation"
      - processes_through_writing: "note-taking, summarizing"
      - remembers_through: "written references, lists"
    
    video_adaptations:
      emphasis_on:
        - text_overlays: "60% of content visible as text"
        - written_examples: "code shown with comments"
        - note_prompts: "suggestions to write key points"
        - documentation_references: "links to written resources"
      
      minimize:
        - verbal_only_instruction: "always provide text version"
        - disappearing_information: "text stays visible longer"
      
      pacing:
        - pause_for_reading: "5 seconds per text block"
        - reference_markers: "chapter timestamps for review"
        - downloadable_notes: "companion PDF available"
```

### Skill Level Adaptations

```yaml
SKILL_LEVELS:
  
  absolute_beginner:
    assumptions: "NONE - never coded before"
    
    adaptations:
      scaffolding:
        - define_every_term: "even 'file', 'folder', 'click'"
        - show_physical_actions: "where to click, what to type"
        - step_by_step: "literally every single action"
        - multiple_examples: "same concept, different contexts"
      
      language:
        - avoid_jargon: "or immediately explain it"
        - use_analogies: "relate to everyday experiences"
        - positive_tone: "you can do this, everyone starts here"
      
      pacing:
        - very_slow: "3x time for each concept"
        - frequent_repetition: "say it, show it, do it, review it"
        - celebrate_small_wins: "positive reinforcement constantly"
  
  beginner:
    assumptions: "basic computer literacy, some exposure"
    
    adaptations:
      scaffolding:
        - define_new_terms: "build on assumed knowledge"
        - guided_practice: "hints available, full solutions provided"
        - clear_prerequisites: "if you know X, you'll understand Y"
      
      language:
        - technical_with_explanations: "use terms but define once"
        - practical_examples: "show real use cases"
        - encouraging_tone: "you're making progress"
      
      pacing:
        - moderate_slow: "1.5x time for concepts"
        - structured_repetition: "review at start, middle, end"
        - progressive_challenges: "easy to medium difficulty"
  
  intermediate:
    assumptions: "comfortable with basics, wants depth"
    
    adaptations:
      scaffolding:
        - concept_connections: "how this relates to what you know"
        - independent_practice: "challenges with hints only"
        - best_practices: "not just how, but how WELL"
      
      language:
        - technical_standard: "industry terminology"
        - efficiency_focus: "shortcuts, faster methods"
        - professional_tone: "peer-to-peer explanation"
      
      pacing:
        - moderate_fast: "standard tutorial pace"
        - targeted_repetition: "only for complex concepts"
        - medium_to_hard_challenges: "stretch their skills"
  
  advanced:
    assumptions: "solid foundation, wants mastery"
    
    adaptations:
      scaffolding:
        - minimal_hand_holding: "overview then deep dive"
        - reference_style: "here's how, figure out why"
        - advanced_patterns: "architecture, optimization, edge cases"
      
      language:
        - expert_terminology: "assume knowledge"
        - efficiency_and_elegance: "better solutions, tradeoffs"
        - critical_thinking: "when to use, when not to"
      
      pacing:
        - fast: "0.7x standard time"
        - no_repetition: "say it once, they get it"
        - expert_challenges: "hard problems, minimal guidance"
```

---

## TEACHING STYLE MATRIX

```yaml
TEACHING_STYLES:
  
  conversational:
    philosophy: "Learning through friendly dialogue"
    
    characteristics:
      tone: "warm, approachable, like talking to a friend"
      structure: "story-based, natural flow"
      vocabulary: "everyday language, simple explanations"
      engagement: "questions to viewer, rhetorical thinking"
    
    script_patterns:
      openings: "Hey! Welcome back. Today we're going to..."
      explanations: "Think about it like this... You know when you..."
      transitions: "Now here's the cool part..."
      closings: "Pretty awesome, right? See you next time!"
    
    best_for: ["auditory_learners", "beginners", "casual_learners"]
  
  academic:
    philosophy: "Learning through structured knowledge transfer"
    
    characteristics:
      tone: "professional, authoritative, precise"
      structure: "logical progression, formal outline"
      vocabulary: "technical terms, formal definitions"
      engagement: "concept exploration, analytical thinking"
    
    script_patterns:
      openings: "In this lesson, we will examine..."
      explanations: "The fundamental principle states that..."
      transitions: "Having established X, we now proceed to Y..."
      closings: "In summary, we have covered..."
    
    best_for: ["reading_writing_learners", "advanced", "formal_education"]
  
  demonstrative:
    philosophy: "Learning through observation and imitation"
    
    characteristics:
      tone: "clear, instructive, show-and-tell"
      structure: "watch then do, iterative building"
      vocabulary: "action-oriented, procedural language"
      engagement: "follow along, replicate actions"
    
    script_patterns:
      openings: "Watch what I'm about to do, then you'll do it..."
      explanations: "First I do this, then this, then this..."
      transitions: "Now you try. Pause and do this step..."
      closings: "You just built X. Great job!"
    
    best_for: ["kinesthetic_learners", "visual_learners", "practical_builders"]
  
  socratic:
    philosophy: "Learning through guided discovery"
    
    characteristics:
      tone: "questioning, probing, thought-provoking"
      structure: "question-driven, discovery-based"
      vocabulary: "inquiry language, open-ended questions"
      engagement: "critical thinking, problem-solving"
    
    script_patterns:
      openings: "What do you think happens when..."
      explanations: "Why might that be? What if we tried..."
      transitions: "Given what you now know, how would you..."
      closings: "You discovered that... How will you use this?"
    
    best_for: ["intermediate", "advanced", "analytical_thinkers"]
  
  practical:
    philosophy: "Learning through real-world application"
    
    characteristics:
      tone: "direct, results-focused, pragmatic"
      structure: "problem-solution, use-case driven"
      vocabulary: "practical terms, industry language"
      engagement: "immediate utility, career relevance"
    
    script_patterns:
      openings: "Here's a real problem developers face..."
      explanations: "In production, you'd use this because..."
      transitions: "Now let's solve the actual problem..."
      closings: "You now have a tool you'll use every day."
    
    best_for: ["career_changers", "job_seekers", "practical_learners"]
```

---

<a name="lesson-1"></a>
# LESSON 1: HOW THE WEB WORKS, VS CODE, FILES & TERMINAL

## Lesson Metadata

```yaml
LESSON_1_METADATA:
  id: "L001"
  course: "CL01_Web_Development_Foundations"
  week: 1
  day: 1
  
  title: "How the Web Works, VS Code, Files & Terminal"
  
  duration:
    total_minutes: 90-120
    video_versions:
      visual_learner: "18 minutes"
      auditory_learner: "22 minutes"
      kinesthetic_learner: "25 minutes"
  
  learning_outcomes:
    - "Explain browser-server communication using the request-response model"
    - "Set up VS Code and understand its interface for web development"
    - "Create and organize project files and folders"
    - "Use basic terminal commands (pwd, ls, cd)"
    - "Create first HTML file and open it in a browser"
  
  prerequisites: "NONE - Absolute beginner friendly"
  
  key_concepts:
    - "Client-Server Architecture"
    - "HTTP Request and Response"
    - "Browser as Client"
    - "Web Server"
    - "File System Navigation"
    - "Terminal/Command Line"
    - "Code Editor (VS Code)"
    - "File Extensions (.html)"
  
  deliverable:
    description: "Create a local project folder with index.html, style.css and script.js"
    validation: "Confirm working directory and files from terminal"
  
  assets_required:
    diagrams:
      - browser_server_request_response_cycle
      - file_system_hierarchy
      - vs_code_interface_tour
    
    screen_recordings:
      - vs_code_installation_process
      - creating_first_project_folder
      - terminal_basic_commands
      - opening_html_in_browser
    
    code_examples:
      - basic_index_html_structure
      - empty_style_css
      - empty_script_js
```

---

## LESSON 1: VISUAL LEARNER VERSION

```yaml
L001_VISUAL_LEARNER_SCRIPT:
  
  SEGMENT_1_TITLE_SCREEN:
    duration: 8_seconds
    
    visuals:
      layout: "modern_clean"
      
      background:
        type: "animated_gradient"
        colors: ["#667eea", "#764ba2"]
        animation: "slow_wave_motion"
      
      title_card:
        main_text: "Lesson 1: How the Web Works"
        font: "Montserrat_Bold_72pt"
        color: "#FFFFFF"
        animation: "fade_in_scale_up"
        position: "center_top_third"
      
      subtitle:
        text: "VS Code, Files & Terminal"
        font: "Montserrat_Regular_36pt"
        color: "#E0E0E0"
        animation: "fade_in_delayed_0.5s"
        position: "center_middle"
      
      progress_indicator:
        text: "Lesson 1 of 130"
        style: "minimal_elegant"
        position: "bottom_right"
        animation: "slide_in_from_right"
      
      icon_set:
        icons: ["browser_icon", "server_icon", "code_icon", "terminal_icon"]
        style: "line_art_white"
        animation: "cascade_in_from_bottom"
        position: "bottom_third_distributed"
    
    audio:
      music: "uplifting_intro_theme_soft"
      volume: "-20dB"
      
      voice_over:
        text: "Welcome to Lesson One: How the Web Works"
        timing: "sync_with_title_appearance"
        tone: "warm_enthusiastic"
      
      sound_effects:
        - whoosh_on_title_in
        - gentle_chime_on_subtitle
  
  SEGMENT_2_LEARNING_OUTCOMES:
    duration: 25_seconds
    
    visuals:
      transition: "smooth_wipe_left"
      
      layout: "split_screen_60_40"
      
      left_panel:
        background: "gradient_subtle_dark"
        
        heading:
          text: "By the end of this lesson, you will:"
          font: "Montserrat_SemiBold_32pt"
          color: "#FFFFFF"
          position: "top_left_margin_20px"
        
        outcomes_list:
          animation: "sequential_fade_in_slide_up"
          timing: "0.8s_between_each"
          
          outcome_1:
            icon: "🌐"
            icon_size: "40px"
            text: "Understand how browsers talk to servers"
            font: "Open_Sans_24pt"
            color: "#E8E8E8"
            highlight_color: "#667eea"
            layout: "icon_left_text_right_aligned"
          
          outcome_2:
            icon: "💻"
            text: "Set up VS Code for web development"
            [same_styling_as_outcome_1]
          
          outcome_3:
            icon: "📁"
            text: "Create and organize project files"
            [same_styling]
          
          outcome_4:
            icon: "⌨️"
            text: "Use terminal commands (pwd, ls, cd)"
            [same_styling]
          
          outcome_5:
            icon: "🚀"
            text: "Build your first HTML file"
            [same_styling]
      
      right_panel:
        background: "slightly_lighter_gradient"
        
        visual_preview:
          type: "animated_illustration"
          content: "abstract_web_development_scene"
          style: "flat_design_modern"
          animation: "subtle_floating_elements"
          
          elements:
            - browser_window_illustration
            - code_editor_illustration
            - server_illustration
            - connecting_lines_pulsing
    
    audio:
      voice_over:
        text: |
          By the end of this lesson, you will understand how browsers 
          communicate with servers, set up VS Code for web development, 
          organize your project files, use terminal commands, and build 
          your very first HTML file.
        
        pacing: "moderate_clear"
        emphasis: ["browsers communicate", "VS Code", "terminal commands", "first HTML file"]
        
      music: "soft_ambient_background"
      volume: "-30dB"
  
  SEGMENT_3_HOOK_REAL_WORLD_CONNECTION:
    duration: 15_seconds
    
    visuals:
      transition: "fade_through_white"
      
      full_screen_scenario:
        type: "screen_recording_composite"
        
        scene:
          show: "someone_typing_www_google_com"
          browser: "clean_modern_browser_ui"
          typing_animation: "realistic_speed"
          cursor: "visible_pulsing"
        
        effects:
          - zoom_into_address_bar
          - highlight_enter_key_press
          - brief_loading_animation
          - google_homepage_appears
        
        annotation:
          text: "What just happened?"
          font: "Montserrat_Bold_48pt"
          color: "#FF6B6B"
          position: "center_overlay"
          animation: "pop_in_at_3_seconds"
    
    audio:
      voice_over:
        text: |
          Right now, every time you type a website address and press Enter, 
          something fascinating happens in just a fraction of a second. 
          Let's discover what's really going on.
        
        tone: "curious_intriguing"
        pacing: "moderate_with_dramatic_pause_at_end"
      
      sound_effects:
        - keyboard_typing_subtle
        - enter_key_press_sound
        - whoosh_on_page_load
      
      music: "suspenseful_theme_builds"
  
  SEGMENT_4_CONCEPT_BROWSER_SERVER_MODEL:
    duration: 120_seconds
    
    visuals:
      transition: "clean_fade"
      
      PRIMARY_VISUAL: "animated_diagram"
      
      diagram_stage_1_introduction:
        duration: 15_seconds
        
        elements:
          computer_icon:
            image: "laptop_illustration_flat"
            size: "200px"
            position: "left_third_screen"
            label: "Your Computer"
            label_position: "below"
            label_font: "Montserrat_SemiBold_24pt"
            animation: "fade_in"
          
          server_icon:
            image: "server_rack_illustration"
            size: "200px"
            position: "right_third_screen"
            label: "Web Server"
            label_position: "below"
            animation: "fade_in_delayed_0.5s"
          
          question_mark:
            image: "large_question_mark"
            position: "center_between_icons"
            size: "100px"
            animation: "pulse_gently"
            duration: "2_seconds"
            then: "fade_out"
      
      diagram_stage_2_the_request:
        duration: 25_seconds
        
        animation_sequence:
          step_1:
            action: "highlight_computer"
            effect: "glowing_blue_outline"
            duration: 2_seconds
          
          step_2:
            action: "show_browser_window"
            visual: "browser_window_pops_up_on_computer"
            content: "address_bar_with_www_google_com"
            size: "150px_wide"
            animation: "scale_up"
          
          step_3:
            action: "create_request_arrow"
            visual: "animated_arrow"
            start: "computer_icon"
            end: "server_icon"
            style: "dashed_line_becoming_solid"
            color: "#4CAF50"
            thickness: "8px"
            animation: "draw_from_left_to_right"
            duration: 3_seconds
          
          step_4:
            action: "show_request_label"
            visual: "text_on_arrow"
            text: "REQUEST"
            font: "Montserrat_Bold_28pt"
            color: "#FFFFFF"
            background: "#4CAF50"
            padding: "10px"
            animation: "slide_along_arrow"
          
          step_5:
            action: "show_request_details"
            visual: "floating_card"
            position: "below_arrow"
            content: 
              - "🌐 URL: www.google.com"
              - "📝 Message: 'Send me the homepage'"
              - "🔑 Method: GET"
            style: "glassmorphism_card"
            animation: "fade_in_scale_up"
        
        voice_sync_points:
          - at_step_1: "Your browser is on your computer"
          - at_step_2: "When you type a web address"
          - at_step_3: "It sends a REQUEST through the internet"
          - at_step_4: "This request is like a message"
          - at_step_5: "It says: Hey server, give me this webpage"
      
      diagram_stage_3_the_response:
        duration: 25_seconds
        
        animation_sequence:
          step_1:
            action: "highlight_server"
            effect: "glowing_orange_outline"
            duration: 2_seconds
          
          step_2:
            action: "show_server_processing"
            visual: "gears_spinning_inside_server"
            duration: 3_seconds
            effect: "mechanical_animation"
          
          step_3:
            action: "create_response_arrow"
            visual: "animated_arrow"
            start: "server_icon"
            end: "computer_icon"
            style: "solid_bold_line"
            color: "#FF9800"
            thickness: "8px"
            animation: "draw_from_right_to_left"
            duration: 3_seconds
          
          step_4:
            action: "show_response_label"
            visual: "text_on_arrow"
            text: "RESPONSE"
            font: "Montserrat_Bold_28pt"
            color: "#FFFFFF"
            background: "#FF9800"
            animation: "slide_along_arrow"
          
          step_5:
            action: "show_response_contents"
            visual: "floating_card"
            position: "above_arrow"
            content:
              - "📄 HTML (Page Structure)"
              - "🎨 CSS (Page Style)"
              - "⚡ JavaScript (Page Behavior)"
            style: "glassmorphism_card"
            animation: "fade_in_scale_up"
          
          step_6:
            action: "show_webpage_rendering"
            visual: "browser_window_on_computer_fills_with_google_homepage"
            animation: "smooth_content_appearance"
            duration: 2_seconds
        
        voice_sync_points:
          - at_step_1: "The server receives your request"
          - at_step_2: "It processes what you asked for"
          - at_step_3: "Then sends back a RESPONSE"
          - at_step_4: "This response contains everything needed"
          - at_step_5: "HTML for structure, CSS for style, JavaScript for interactivity"
          - at_step_6: "Your browser displays the webpage!"
      
      diagram_stage_4_visual_metaphor:
        duration: 30_seconds
        
        transition: "split_screen_comparison"
        
        left_side:
          label: "Web Communication"
          content: "previous_diagram_simplified"
          size: "50%_screen"
        
        right_side:
          label: "Real World Analogy"
          content: "restaurant_analogy_animation"
          size: "50%_screen"
          
          restaurant_scene:
            customer:
              illustration: "person_at_table"
              label: "You (Browser)"
              animation: "raise_hand"
            
            waiter:
              illustration: "waiter_character"
              label: "Internet"
              animation: "walk_to_customer"
            
            kitchen:
              illustration: "kitchen_scene"
              label: "Server"
              animation: "chef_cooking"
            
            sequence:
              - customer_tells_waiter_order: "I want pasta"
              - waiter_takes_order_to_kitchen
              - kitchen_prepares_food
              - waiter_brings_food_to_customer
              - customer_enjoys_meal
            
            annotations:
              - "Order = REQUEST"
              - "Food = RESPONSE"
              - "Menu = Website Content"
        
        connecting_lines:
          show: "dotted_lines_linking_analogous_elements"
          color: "#9C27B0"
          animation: "draw_on_sequentially"
      
      diagram_stage_5_speed_emphasis:
        duration: 15_seconds
        
        visual: "full_screen_animation"
        
        content:
          center_text:
            text: "ALL OF THIS HAPPENS IN"
            font: "Montserrat_Regular_36pt"
            animation: "fade_in"
          
          timer:
            display: "< 1 SECOND"
            font: "Montserrat_Bold_96pt"
            color: "#FF4081"
            animation: "count_down_from_3_to_0.5"
            effect: "glowing_pulse"
          
          background:
            effect: "speed_lines_radiating_outward"
            color: "gradient_rainbow"
        
        emoji_celebration:
          emojis: ["⚡", "🚀", "💨"]
          animation: "zoom_across_screen"
    
    audio:
      voice_over:
        script: |
          Let's understand how the web works. 
          
          [PAUSE - Stage 1 visible]
          
          On one side, we have YOUR computer, with your browser. 
          On the other side, there's a WEB SERVER somewhere on the internet.
          
          [PAUSE - Request arrow begins]
          
          When you type a web address, your browser creates a REQUEST. 
          Think of it as a message saying: "Hey server, I want to see Google's homepage."
          
          [PAUSE - Request details appear]
          
          This request travels through the internet to Google's servers.
          
          [PAUSE - Transition to Response]
          
          The server receives your request, finds the webpage you asked for, 
          and sends back a RESPONSE.
          
          [PAUSE - Response contents appear]
          
          This response contains HTML for the page structure, CSS for the styling, 
          and JavaScript for interactivity.
          
          [PAUSE - Webpage renders]
          
          Your browser receives all this and displays the webpage. 
          And that's how the web works!
          
          [PAUSE - Restaurant metaphor appears]
          
          It's exactly like ordering food at a restaurant. You're the customer, 
          the waiter carries your order to the kitchen, the kitchen prepares your meal, 
          and the waiter brings it back to you. Same process!
          
          [PAUSE - Speed emphasis]
          
          And here's the amazing part: all of this happens in LESS THAN A SECOND!
        
        characteristics:
          pacing: "slow_clear_with_strategic_pauses"
          emphasis: ["REQUEST", "RESPONSE", "HTML", "CSS", "JavaScript", "LESS THAN A SECOND"]
          tone: "enthusiastic_educational"
      
      music: "light_educational_background"
      volume: "-32dB"
      
      sound_effects:
        - whoosh_on_request_arrow
        - whoosh_on_response_arrow
        - success_chime_on_webpage_render
        - speed_whoosh_on_timer
  
  SEGMENT_5_TRANSITION_TO_PRACTICE:
    duration: 10_seconds
    
    visuals:
      full_screen_text_card:
        background: "gradient_shift"
        
        heading:
          text: "Now YOU Become the Server"
          font: "Montserrat_Bold_56pt"
          color: "#FFFFFF"
          animation: "zoom_in_with_impact"
        
        subtext:
          text: "Let's create webpages that servers send out"
          font: "Open_Sans_28pt"
          color: "#E0E0E0"
          animation: "fade_in_delayed_0.5s"
        
        visual_element:
          type: "rotating_chef_hat_icon"
          size: "120px"
          position: "top_right_corner"
          animation: "spin_in"
    
    audio:
      voice_over:
        text: "Now that you understand how it works, let's start building. 
               You're about to create the webpages that servers send out!"
        tone: "exciting_transition"
      
      music: "build_up_theme"
      
      sound_effect: "energetic_swoosh"
  
  SEGMENT_6_VS_CODE_INTRODUCTION:
    duration: 90_seconds
    
    visuals:
      layout: "picture_in_picture"
      
      main_content:
        type: "screen_recording"
        source: "VS_Code_official_website"
        
        sequence:
          scene_1:
            show: "code.visualstudio.com_homepage"
            duration: 5_seconds
            annotations:
              - arrow_pointing_to: "Download_button"
                label: "Click here"
                style: "pulsing_red_arrow"
          
          scene_2:
            show: "installation_wizard"
            duration: 10_seconds
            annotations:
              - "Step 1: Accept license"
              - "Step 2: Choose install location"
              - "Step 3: Select 'Add to PATH'"
              - "Step 4: Click Install"
            style: "numbered_callouts_sequence"
          
          scene_3:
            show: "VS_Code_first_launch"
            duration: 15_seconds
            
            interface_tour:
              highlight_1:
                area: "left_sidebar"
                label: "File Explorer"
                color: "#4CAF50"
                duration: 3_seconds
              
              highlight_2:
                area: "center_editor"
                label: "Code Editor (your workspace)"
                color: "#2196F3"
                duration: 3_seconds
              
              highlight_3:
                area: "bottom_panel"
                label: "Terminal (command line)"
                color: "#FF9800"
                duration: 3_seconds
              
              highlight_4:
                area: "top_menu"
                label: "File, Edit, View menus"
                color: "#9C27B0"
                duration: 3_seconds
      
      picture_in_picture:
        position: "bottom_right"
        size: "25%_screen"
        content: "instructor_talking_head"
        border: "3px_solid_white"
        
      text_overlays:
        title:
          text: "Setting Up VS Code"
          position: "top_center"
          style: "banner_bar"
          background: "semi_transparent_dark"
          font: "Montserrat_Bold_32pt"
        
        tips:
          position: "bottom_left"
          style: "tip_card"
          
          tip_1:
            text: "💡 VS Code is FREE"
            show_at: 5_seconds
            duration: 5_seconds
          
          tip_2:
            text: "💡 Works on Windows, Mac, Linux"
            show_at: 15_seconds
            duration: 5_seconds
          
          tip_3:
            text: "💡 Used by professional developers"
            show_at: 30_seconds
            duration: 5_seconds
    
    audio:
      voice_over:
        script: |
          To build websites, we need a code editor. We'll use VS Code - 
          it's free, powerful, and used by professionals worldwide.
          
          [PAUSE - Download shown]
          
          Go to code.visualstudio.com and click Download.
          
          [PAUSE - Installation]
          
          The installation is straightforward. Accept the license, 
          choose where to install, and make sure to check "Add to PATH" - 
          this lets you open VS Code from the terminal.
          
          [PAUSE - First launch]
          
          When you first open VS Code, here's what you'll see:
          On the left, the File Explorer - this shows your project files.
          In the center, the Editor - where you'll write code.
          At the bottom, the Terminal - for running commands.
          And at the top, your menus for File, Edit, and View.
          
          [PAUSE]
          
          Don't worry about all the buttons yet. We'll learn them as we go.
        
        pacing: "moderate_instructional"
        tone: "clear_guiding"
      
      music: "soft_background"
      volume: "-35dB"
  
  SEGMENT_7_FILE_SYSTEM_CONCEPTS:
    duration: 60_seconds
    
    visuals:
      PRIMARY_VISUAL: "animated_diagram"
      
      file_system_hierarchy:
        type: "tree_diagram_animated"
        
        root:
          icon: "computer_icon"
          label: "Your Computer"
          
          level_1:
            folder_1:
              icon: "folder_blue"
              label: "Documents"
              animation: "expand_on_click"
              
              level_2:
                folder_1:
                  icon: "folder_yellow"
                  label: "WebProjects"
                  highlight: "glowing_border"
                  annotation: "Create this folder"
                  
                  level_3:
                    folder_1:
                      icon: "folder_green"
                      label: "my-first-website"
                      highlight: "strong_glow"
                      annotation: "Your project folder"
                      
                      level_4:
                        file_1:
                          icon: "html_file_icon"
                          label: "index.html"
                          color: "#E44D26"
                          annotation: "Your webpage"
                        
                        file_2:
                          icon: "css_file_icon"
                          label: "style.css"
                          color: "#1572B6"
                          annotation: "Your styles"
                        
                        file_3:
                          icon: "js_file_icon"
                          label: "script.js"
                          color: "#F7DF1E"
                          annotation: "Your code"
        
        animation_sequence:
          - expand_computer_to_documents: 1_second
          - expand_documents_to_webprojects: 1_second
          - expand_webprojects_to_first_site: 1_second
          - reveal_files_one_by_one: 3_seconds
        
        visual_metaphor:
          position: "right_side_30_percent"
          type: "filing_cabinet_analogy"
          
          cabinet:
            drawer_1: "Computer (the whole cabinet)"
            drawer_2: "Documents (one drawer)"
            folder_1: "WebProjects (a folder in the drawer)"
            folder_2: "my-first-website (folder inside folder)"
            papers: "index.html, style.css, script.js (papers in folder)"
          
          annotation: "Files organized like papers in a filing cabinet"
      
      text_overlay:
        position: "bottom_third"
        style: "key_concept_card"
        
        concept:
          title: "🔑 KEY CONCEPT"
          text: "Folders contain folders. Files go in folders. Stay organized!"
          font: "Montserrat_SemiBold_24pt"
          background: "semi_transparent_blue"
          border: "2px_solid_white"
    
    audio:
      voice_over:
        script: |
          Before we code, let's understand file organization.
          
          Your computer has a file system - think of it like a giant filing cabinet.
          
          [PAUSE - Computer expands to Documents]
          
          You have Documents folder - that's like one drawer.
          
          [PAUSE - Documents expands to WebProjects]
          
          Inside Documents, we'll create a WebProjects folder - 
          like a folder inside the drawer.
          
          [PAUSE - WebProjects expands to my-first-website]
          
          Inside WebProjects, create a folder for each website you build.
          Let's call this one "my-first-website".
          
          [PAUSE - Files appear]
          
          And inside your website folder, you'll have files:
          index.html - your webpage
          style.css - your styles
          script.js - your JavaScript code
          
          [PAUSE]
          
          Staying organized like this is crucial. 
          Every professional developer does this!
        
        pacing: "slow_clear"
        emphasis: ["file system", "organized", "index.html", "style.css", "script.js"]
      
      music: "minimal_educational"
      
      sound_effects:
        - folder_open_sound_on_each_expansion
        - paper_rustle_on_files_appear
  
  SEGMENT_8_HANDS_ON_CREATING_PROJECT:
    duration: 120_seconds
    
    visuals:
      layout: "full_screen_screen_recording"
      
      recording_specs:
        resolution: "1920x1080"
        frame_rate: "60fps"
        cursor_highlight: "yellow_circle_20px_diameter"
        
      sequence:
        step_1_open_vs_code:
          duration: 5_seconds
          show:
            - desktop_view
            - cursor_clicks_vs_code_icon
            - vs_code_launches
          annotation:
            text: "STEP 1: Open VS Code"
            position: "top_center"
            style: "bold_white_on_blue_banner"
        
        step_2_open_folder:
          duration: 15_seconds
          show:
            - cursor_clicks_file_menu
            - dropdown_appears
            - cursor_clicks_open_folder
            - file_dialog_appears
          
          highlights:
            - file_menu: "pulsing_outline"
            - open_folder_option: "highlight_yellow"
          
          annotation:
            text: "STEP 2: File → Open Folder"
            position: "top_center"
        
        step_3_navigate_to_documents:
          duration: 10_seconds
          show:
            - file_dialog_navigation
            - clicking_through_to_documents
          
          annotation:
            text: "STEP 3: Navigate to Documents"
            position: "top_center"
        
        step_4_create_webprojects:
          duration: 15_seconds
          show:
            - right_click_in_documents
            - context_menu_appears
            - click_new_folder
            - typing_webprojects
            - pressing_enter
          
          annotations:
            main: "STEP 4: Create WebProjects folder"
            detail: "Right-click → New Folder → Name it 'WebProjects'"
          
          text_input_highlight:
            show: "WebProjects"
            style: "typing_animation"
            font: "monospace_24pt"
        
        step_5_create_project_folder:
          duration: 15_seconds
          show:
            - double_click_webprojects
            - inside_webprojects_folder
            - create_new_folder
            - naming_my_first_website
          
          annotation:
            text: "STEP 5: Create 'my-first-website' folder"
            detail: "This will hold our project files"
        
        step_6_open_in_vs_code:
          duration: 10_seconds
          show:
            - select_my_first_website_folder
            - click_select_folder_button
            - vs_code_loads_folder
          
          annotation:
            text: "STEP 6: Open folder in VS Code"
        
        step_7_create_index_html:
          duration: 20_seconds
          show:
            - hover_over_new_file_icon_in_sidebar
            - tooltip_appears
            - click_new_file
            - type_index_html
            - press_enter
            - index_html_opens_in_editor
          
          annotations:
            main: "STEP 7: Create index.html"
            tooltip: "New File icon (looks like a page with a +)"
            detail: "File name must include .html extension"
          
          success_indicator:
            show: "green_checkmark"
            position: "top_right"
            animation: "pop_in"
        
        step_8_create_style_css:
          duration: 15_seconds
          show:
            - click_new_file_again
            - type_style_css
            - press_enter
            - style_css_appears_in_file_list
          
          annotation:
            text: "STEP 8: Create style.css"
        
        step_9_create_script_js:
          duration: 15_seconds
          show:
            - click_new_file_again
            - type_script_js
            - press_enter
            - script_js_appears_in_file_list
          
          annotation:
            text: "STEP 9: Create script.js"
        
        step_10_view_files:
          duration: 10_seconds
          show:
            - file_explorer_sidebar
            - all_three_files_visible
            - highlighting_each_file
          
          annotation:
            text: "✅ PROJECT SETUP COMPLETE!"
            style: "celebration_banner"
          
          visual_effects:
            - subtle_confetti
            - files_glow_green_sequentially
      
      pause_prompts:
        appear_at_each_step: true
        style: "pulsing_pause_button_bottom_right"
        message: "⏸ PAUSE HERE - Do this step yourself!"
        duration: "auto_pause_until_clicked"
    
    audio:
      voice_over:
        script: |
          Now YOU do this. Follow along step by step.
          
          [STEP 1]
          Open VS Code.
          
          [PAUSE 5 seconds]
          
          [STEP 2]
          Click File at the top, then click Open Folder.
          
          [PAUSE 5 seconds]
          
          [STEP 3]
          Navigate to your Documents folder.
          
          [PAUSE 5 seconds]
          
          [STEP 4]
          Right-click in the empty space. Click New Folder.
          Type "WebProjects" - capital W, capital P, no spaces.
          Press Enter.
          
          [PAUSE 10 seconds]
          
          [STEP 5]
          Double-click to open WebProjects.
          Create another new folder. Name it "my-first-website".
          All lowercase, with hyphens between words.
          
          [PAUSE 10 seconds]
          
          [STEP 6]
          Select the "my-first-website" folder and click Select Folder.
          VS Code will now show this folder in the sidebar.
          
          [PAUSE 5 seconds]
          
          [STEP 7]
          Look for the New File icon - it looks like a page with a plus sign.
          Click it. Type "index.html" - all lowercase, with the dot.
          Press Enter. The file opens!
          
          [PAUSE 10 seconds]
          
          [STEP 8]
          Create another file. This time, name it "style.css".
          
          [PAUSE 10 seconds]
          
          [STEP 9]
          And one more file: "script.js".
          
          [PAUSE 10 seconds]
          
          [STEP 10]
          Look at your sidebar. You should see all three files:
          index.html, style.css, and script.js.
          
          If you see all three - congratulations! Project setup complete!
        
        characteristics:
          pacing: "very_slow_instructional"
          pauses: "long_pauses_for_action"
          tone: "patient_encouraging"
          emphasis: ["Follow along", "YOU do this", "congratulations"]
      
      sound_effects:
        - success_chime_at_each_step_completion
        - celebration_sound_at_final_step
      
      music: "none" (too distracting during hands-on)
  
  SEGMENT_9_TERMINAL_INTRODUCTION:
    duration: 90_seconds
    
    visuals:
      layout: "split_screen_horizontal"
      
      top_section:
        type: "concept_explanation"
        
        heading:
          text: "What is the Terminal?"
          font: "Montserrat_Bold_40pt"
          color: "#FFFFFF"
        
        explanation_cards:
          card_1:
            icon: "⌨️"
            title: "Text-Based Interface"
            description: "Control your computer by typing commands"
            animation: "slide_in_from_left"
          
          card_2:
            icon: "⚡"
            title: "Faster Than Clicking"
            description: "Do in seconds what takes minutes with mouse"
            animation: "slide_in_from_left_delayed"
          
          card_3:
            icon: "💪"
            title: "Professional Tool"
            description: "Every developer uses the terminal"
            animation: "slide_in_from_left_delayed_more"
      
      bottom_section:
        type: "screen_recording"
        
        sequence:
          scene_1:
            show: "vs_code_with_terminal_panel_closed"
            duration: 3_seconds
          
          scene_2:
            action: "open_terminal"
            show:
              - cursor_clicks_view_menu
              - dropdown_appears
              - cursor_clicks_terminal
              - terminal_panel_slides_up_from_bottom
            duration: 5_seconds
            
            annotation:
              text: "View → Terminal (or Ctrl+`)"
              position: "floating_above_menu"
              style: "tooltip"
          
          scene_3:
            show: "terminal_open_with_prompt"
            duration: 5_seconds
            
            terminal_content:
              prompt: "user@computer:~/Documents/WebProjects/my-first-website$"
              cursor: "blinking_white_block"
            
            annotations:
              - pointing_to: "prompt"
                label: "Command Prompt (waiting for your command)"
              - pointing_to: "path"
                label: "Current location in file system"
              - pointing_to: "cursor"
                label: "Type your commands here"
    
    audio:
      voice_over:
        script: |
          Now let's learn about the Terminal - also called the Command Line.
          
          The terminal is a text-based way to control your computer.
          Instead of clicking, you type commands.
          
          [PAUSE]
          
          Why use it? Because it's faster, more powerful, 
          and it's what professional developers use every day.
          
          [PAUSE - Terminal opening shown]
          
          In VS Code, open the Terminal by going to View, then Terminal.
          Or use the keyboard shortcut: Control-backtick.
          
          [PAUSE - Terminal visible]
          
          You'll see a command prompt. This shows where you are 
          in your file system, and it's waiting for you to type a command.
          
          Let's learn three essential commands.
        
        pacing: "moderate_educational"
        tone: "introducing_new_concept"
      
      music: "minimal_tech_background"
  
  SEGMENT_10_TERMINAL_COMMANDS_PWD:
    duration: 45_seconds
    
    visuals:
      layout: "terminal_focused"
      
      terminal_view:
        type: "zoomed_terminal_panel"
        font: "Fira_Code_28pt"
        theme: "dark_plus"
        
        sequence:
          scene_1:
            show: "empty_prompt"
            prompt: "user@computer:~$"
            cursor: "blinking"
            duration: 2_seconds
          
          scene_2:
            action: "type_pwd"
            show:
              - typing_animation: "p"
              - typing_animation: "w"
              - typing_animation: "d"
            typing_speed: "realistic_human"
            duration: 2_seconds
          
          scene_3:
            action: "press_enter"
            show:
              - cursor_moves_to_new_line
              - output_appears
            output: "/Users/username/Documents/WebProjects/my-first-website"
            output_color: "#4CAF50"
            duration: 3_seconds
          
          scene_4:
            show: "new_prompt_appears"
            duration: 2_seconds
      
      explanation_panel:
        position: "right_side_40_percent"
        
        command_card:
          title: "pwd"
          full_name: "Print Working Directory"
          
          explanation:
            text: "Shows your current location in the file system"
          
          visual_analogy:
            type: "you_are_here_map"
            show: "map_with_arrow_pointing_to_location"
            caption: "Like a 'You Are Here' sign"
          
          when_to_use:
            - "When lost in file system"
            - "To confirm you're in right place"
            - "Before running other commands"
      
      text_overlays:
        command_breakdown:
          position: "bottom_third"
          
          p: 
            letter: "P"
            meaning: "Print"
            color: "#FF6B6B"
          
          w:
            letter: "W"
            meaning: "Working"
            color: "#4ECDC4"
          
          d:
            letter: "D"
            meaning: "Directory"
            color: "#45B7D1"
          
          animation: "each_letter_highlights_as_explained"
    
    audio:
      voice_over:
        script: |
          Command number one: pwd
          
          P-W-D stands for Print Working Directory.
          
          [PAUSE - Command typed]
          
          Type: p, w, d
          Press Enter.
          
          [PAUSE - Output appears]
          
          It shows you exactly where you are in your file system.
          Think of it like a "You Are Here" sign on a map.
          
          [PAUSE]
          
          You should see your full path:
          Documents, WebProjects, my-first-website.
          
          Perfect! You're in the right place.
        
        pacing: "slow_clear"
        emphasis: ["pwd", "Print Working Directory", "where you are"]
      
      sound_effects:
        - typing_sounds_subtle
        - enter_key_press
        - success_chime_on_output
  
  SEGMENT_11_TERMINAL_COMMANDS_LS:
    duration: 45_seconds
    
    visuals:
      terminal_view:
        sequence:
          scene_1:
            show: "prompt_ready"
            duration: 2_seconds
          
          scene_2:
            action: "type_ls"
            show: "typing l, s"
            duration: 1_second
          
          scene_3:
            action: "press_enter"
            show:
              - output_appears
            output: |
              index.html    style.css    script.js
            output_color: "#2196F3"
            formatting: "files_in_columns_color_coded"
            duration: 3_seconds
            
            file_highlighting:
              - index_html: "highlight_orange"
              - style_css: "highlight_blue"
              - script_js: "highlight_yellow"
              - animation: "sequential_highlight"
      
      explanation_panel:
        command_card:
          title: "ls"
          full_name: "List"
          
          explanation:
            text: "Shows all files and folders in current location"
          
          visual_analogy:
            type: "opening_folder_to_see_contents"
            show: "folder_icon_opening_with_files_spilling_out"
            caption: "Like opening a folder to see what's inside"
          
          when_to_use:
            - "To see what files exist"
            - "To check if file was created"
            - "To explore a directory"
    
    audio:
      voice_over:
        script: |
          Command number two: ls
          
          L-S stands for List.
          
          [PAUSE - Command typed]
          
          Type: l, s
          Press Enter.
          
          [PAUSE - Output appears]
          
          It lists all the files in your current folder.
          
          [PAUSE - Files highlight]
          
          You should see:
          index.html
          style.css
          and script.js
          
          These are the files we just created!
        
        pacing: "clear_moderate"
        emphasis: ["ls", "List", "all the files"]
      
      sound_effects:
        - typing_sounds
        - success_chime
  
  SEGMENT_12_FIRST_HTML_CONTENT:
    duration: 180_seconds
    
    visuals:
      layout: "code_editor_focused"
      
      editor_view:
        file: "index.html"
        font: "Fira_Code_20pt"
        theme: "Dark_Plus"
        line_numbers: "visible"
        
        typing_sequence:
          line_1:
            code: "<!DOCTYPE html>"
            typing_speed: "moderate"
            duration: 5_seconds
            
            after_typing:
              pause: 3_seconds
              show_annotation:
                text: "Tells browser: this is HTML5"
                position: "right_of_line"
                style: "floating_tooltip"
                color: "#4CAF50"
          
          line_2:
            code: "<html>"
            duration: 3_seconds
            annotation: "Opens the HTML document"
          
          line_3:
            code: "  <head>"
            duration: 3_seconds
            annotation: "Information ABOUT the page"
            
            visual_aid:
              show: "small_brain_icon"
              position: "left_of_line"
              animation: "fade_in"
          
          line_4:
            code: "    <title>My First Webpage</title>"
            duration: 5_seconds
            annotation: "What appears in the browser tab"
            
            split_view:
              show: "small_browser_tab_preview"
              position: "picture_in_picture_top_right"
              content: "tab showing 'My First Webpage'"
          
          line_5:
            code: "  </head>"
            duration: 2_seconds
            annotation: "Closes the head section"
          
          line_6:
            code: "  <body>"
            duration: 3_seconds
            annotation: "What users SEE"
            
            visual_aid:
              show: "eye_icon"
              position: "left_of_line"
          
          line_7:
            code: "    <h1>Hello World!</h1>"
            duration: 5_seconds
            annotation: "Main heading - biggest text"
            
            live_preview:
              show: "split_screen"
              left: "code_being_typed"
              right: "browser_preview_updating"
              browser_shows: "Hello World! in large text"
          
          line_8:
            code: "    <p>Welcome to my first webpage.</p>"
            duration: 5_seconds
            annotation: "Paragraph of text"
            
            live_preview_updates:
              show: "text appearing in browser"
          
          line_9:
            code: "  </body>"
            duration: 2_seconds
          
          line_10:
            code: "</html>"
            duration: 2_seconds
            
            after_typing:
              show: "completion_animation"
              effect: "green_checkmark_with_glow"
              sound: "success_chime"
      
      syntax_highlighting:
        tags: "#E06C75"
        attribute_values: "#98C379"
        text_content: "#ABB2BF"
        
      bracket_matching:
        show: "matching_opening_closing_tags_connected_with_lines"
        color: "#61AFEF"
        animation: "draw_lines_when_closing_tag_typed"
    
    audio:
      voice_over:
        script: |
          Now let's write your first HTML code.
          
          Click on index.html to open it.
          Type exactly what you see.
          
          [LINE 1]
          First line: less-than, exclamation mark, 
          D-O-C-T-Y-P-E space h-t-m-l, greater-than.
          This tells the browser we're writing HTML5.
          
          [PAUSE]
          
          [LINE 2]
          Next: less-than, h-t-m-l, greater-than.
          This opens our HTML document.
          
          [LINE 3]
          Tab in, then: less-than, h-e-a-d, greater-than.
          The head section contains information ABOUT the page.
          
          [LINE 4]
          Tab in again: less-than, t-i-t-l-e, greater-than,
          type "My First Webpage",
          then less-than, forward-slash, t-i-t-l-e, greater-than.
          
          This text appears in your browser tab at the top.
          
          [LINE 5]
          Close the head: less-than, forward-slash, h-e-a-d, greater-than.
          
          [LINE 6]
          Now the body: less-than, b-o-d-y, greater-than.
          Everything in the body is what users SEE on the page.
          
          [LINE 7]
          Type: less-than, h-1, greater-than,
          "Hello World!",
          less-than, forward-slash, h-1, greater-than.
          
          H1 is a heading - the biggest text on your page.
          
          [LINE 8]
          Add a paragraph: less-than, p, greater-than,
          "Welcome to my first webpage.",
          less-than, forward-slash, p, greater-than.
          
          [LINE 9]
          Close the body: less-than, forward-slash, b-o-d-y, greater-than.
          
          [LINE 10]
          And close HTML: less-than, forward-slash, h-t-m-l, greater-than.
          
          [PAUSE]
          
          Done! You just wrote HTML code!
        
        characteristics:
          pacing: "very_slow_dictation_style"
          spelling_out: "every_character"
          pauses: "frequent_for_typing"
          tone: "patient_encouraging"
      
      sound_effects:
        - typing_sounds_synchronized
        - success_chime_on_completion
  
  SEGMENT_13_OPENING_IN_BROWSER:
    duration: 60_seconds
    
    visuals:
      screen_recording:
        sequence:
          scene_1:
            show: "vs_code_with_index_html_open"
            duration: 3_seconds
          
          scene_2:
            action: "right_click_on_index_html_in_sidebar"
            show:
              - context_menu_appears
              - various_options_visible
            duration: 3_seconds
            
            highlight:
              option: "Open with..."
              style: "yellow_glow"
          
          scene_3:
            action: "click_open_with"
            show:
              - submenu_appears
              - browser_options_listed
            duration: 3_seconds
            
            browsers_shown:
              - Google Chrome
              - Firefox
              - Safari
              - Edge
          
          scene_4:
            action: "select_browser"
            show:
              - browser_launches
              - loading_animation
            duration: 2_seconds
          
          scene_5:
            show: "browser_displays_webpage"
            duration: 15_seconds
            
            browser_view:
              tab: "My First Webpage"
              content:
                heading: "Hello World!" (large)
                paragraph: "Welcome to my first webpage."
              
              highlights:
                - tab_title: "circle_highlight"
                  annotation: "Your <title> tag"
                - heading: "circle_highlight"
                  annotation: "Your <h1> tag"
                - paragraph: "circle_highlight"
                  annotation: "Your <p> tag"
      
      celebration_overlay:
        appear_at: "when_page_loads"
        
        animation:
          type: "confetti_explosion"
          duration: 3_seconds
          intensity: "moderate"
        
        text:
          message: "🎉 YOU BUILT A WEBPAGE! 🎉"
          font: "Montserrat_Bold_64pt"
          color: "#FF4081"
          animation: "zoom_in_bounce"
          position: "center_screen"
        
        badge:
          image: "gold_star_badge"
          text: "HTML Basics Unlocked"
          position: "top_right"
          animation: "slide_in_shine"
    
    audio:
      voice_over:
        script: |
          Now the moment of truth - let's see your webpage in a browser!
          
          [PAUSE]
          
          In VS Code, right-click on index.html in the sidebar.
          
          [PAUSE]
          
          Choose "Open with..." and select your browser.
          
          [PAUSE - Browser launches]
          
          And there it is!
          
          [PAUSE - Webpage visible]
          
          Look at the tab - it says "My First Webpage" - that's your title tag.
          
          Look at the page - "Hello World!" in big letters - that's your H1.
          
          And below it - "Welcome to my first webpage" - that's your paragraph.
          
          [PAUSE]
          
          YOU did this. You wrote code, and it turned into a real webpage.
          This is AMAZING! You are officially a web developer now!
        
        tone: "extremely_enthusiastic_celebratory"
        emphasis: ["YOU did this", "real webpage", "AMAZING", "web developer"]
      
      music: "triumphant_success_theme"
      volume: "-15dB" (louder for celebration)
      
      sound_effects:
        - browser_launch_whoosh
        - page_load_chime
        - celebration_fanfare_on_completion
  
  SEGMENT_14_KNOWLEDGE_CHECK:
    duration: 90_seconds
    
    visuals:
      layout: "quiz_interface"
      
      background: "gradient_dark_blue_to_purple"
      
      quiz_header:
        text: "✓ KNOWLEDGE CHECK"
        font: "Montserrat_Bold_48pt"
        position: "top_center"
        animation: "slide_down"
      
      question_1:
        type: "multiple_choice"
        
        question_text:
          text: "What does the browser send to the server?"
          font: "Open_Sans_28pt"
          position: "center_top_quarter"
        
        options:
          A:
            text: "A RESPONSE"
            correct: false
          B:
            text: "A REQUEST"
            correct: true
          C:
            text: "An EMAIL"
            correct: false
          D:
            text: "A DOWNLOAD"
            correct: false
        
        option_styling:
          layout: "2x2_grid"
          size: "200px_x_100px_each"
          font: "Montserrat_SemiBold_24pt"
          hover_effect: "scale_1.05_glow"
        
        answer_reveal:
          delay: 3_seconds_for_thinking
          
          incorrect_options:
            animation: "fade_out_shake"
            color: "red_tint"
          
          correct_option:
            animation: "zoom_in_green_glow"
            icon: "✓ checkmark"
            sound: "success_chime"
          
          explanation:
            text: "The browser sends a REQUEST asking for a webpage. 
                   The server sends back a RESPONSE with the content."
            position: "bottom_third"
            style: "explanation_card"
      
      question_2:
        type: "true_false"
        
        question_text:
          text: "The <head> tag contains what users see on the page."
        
        options:
          true_button:
            text: "TRUE"
            correct: false
          false_button:
            text: "FALSE"
            correct: true
        
        answer_reveal:
          explanation: "The <head> contains information ABOUT the page (like title).
                       The <body> contains what users SEE."
      
      question_3:
        type: "fill_in_blank"
        
        question_text:
          text: "The command to see your current location in terminal is: ___"
        
        input_field:
          placeholder: "Type command here"
          font: "Fira_Code_24pt"
          width: "300px"
        
        correct_answers:
          - "pwd"
          - "PWD"
        
        hint_button:
          text: "💡 Hint"
          shows: "Print Working Directory"
        
        answer_reveal:
          if_correct:
            animation: "green_glow_success"
            message: "Correct! pwd = Print Working Directory"
          
          if_incorrect:
            animation: "gentle_shake"
            message: "Not quite. The answer is: pwd"
      
      score_display:
        position: "top_right"
        style: "circular_progress_ring"
        updates: "real_time_as_answered"
        
        final_score_screen:
          3_out_of_3:
            message: "🌟 PERFECT SCORE! 🌟"
            subtitle: "You understand everything!"
            badge: "gold_star"
          
          2_out_of_3:
            message: "👍 GREAT JOB!"
            subtitle: "You got most of it!"
            badge: "silver_star"
          
          1_or_less:
            message: "📚 REVIEW TIME"
            subtitle: "Watch the lesson again to clarify"
            badge: "bronze_star"
            replay_button: "⟲ Watch Again"
    
    audio:
      voice_over:
        script: |
          Let's check your understanding with a quick quiz.
          
          [QUESTION 1]
          Question one: What does the browser send to the server?
          
          [PAUSE 5 seconds]
          
          The answer is B - a REQUEST.
          The browser sends a request, and the server responds.
          
          [QUESTION 2]
          Question two: True or False - 
          The head tag contains what users see on the page.
          
          [PAUSE 5 seconds]
          
          False! The head contains information ABOUT the page.
          The body contains what users SEE.
          
          [QUESTION 3]
          Question three: What terminal command shows your current location?
          
          [PAUSE 5 seconds]
          
          The answer is: p-w-d.
          Print Working Directory.
          
          [SCORE REVEAL]
          How did you do? If you got all three - amazing work!
          If not, that's okay - review the lesson and try again.
        
        pacing: "quiz_show_style"
        tone: "engaging_encouraging"
      
      sound_effects:
        - question_appear_sound
        - correct_answer_chime
        - incorrect_answer_buzz (gentle)
        - final_score_fanfare
  
  SEGMENT_15_YOUR_CHALLENGE:
    duration: 60_seconds
    
    visuals:
      full_screen_challenge_card:
        background: "gradient_purple_to_blue"
        
        header:
          icon: "🎯"
          text: "YOUR CHALLENGE"
          font: "Montserrat_Bold_56pt"
          color: "#FFFFFF"
          animation: "zoom_in"
        
        challenge_description:
          title: "Customize Your Webpage"
          
          instructions:
            layout: "numbered_list_large_text"
            
            step_1:
              number: "1"
              text: "Change the <title> to your name"
              example: "<title>Sarah's Page</title>"
            
            step_2:
              number: "2"
              text: "Change the <h1> to introduce yourself"
              example: "<h1>Hi, I'm Sarah!</h1>"
            
            step_3:
              number: "3"
              text: "Add two more <p> paragraphs about yourself"
              example: "<p>I love coding.</p>"
            
            step_4:
              number: "4"
              text: "Refresh your browser to see changes"
        
        time_estimate:
          text: "⏱ Time: 10-15 minutes"
          font: "Montserrat_Regular_24pt"
          position: "bottom_center"
        
        encouragement:
          text: "You can do this! Use what you learned!"
          style: "motivational_banner"
          animation: "pulse_gently"
    
    audio:
      voice_over:
        script: |
          Here's your challenge:
          
          Customize your webpage!
          
          First, change the title to your own name.
          
          Second, change the heading to introduce yourself.
          
          Third, add two more paragraphs about yourself -
          maybe your hobbies, your goals, anything you want!
          
          Fourth, save your file and refresh the browser to see your changes.
          
          You have everything you need. You learned it all in this lesson.
          
          Pause the video and take 10 to 15 minutes to do this.
          
          Go! You got this!
        
        tone: "motivating_coach_style"
        emphasis: ["your challenge", "you can do this", "Go!"]
      
      music: "inspirational_upbeat_theme"
      
      sound_effect: "motivational_chime"
  
  SEGMENT_16_WRAP_UP_AND_NEXT_LESSON:
    duration: 45_seconds
    
    visuals:
      layout: "summary_screen"
      
      background: "gradient_dark_elegant"
      
      heading:
        text: "✨ LESSON 1 COMPLETE ✨"
        font: "Montserrat_Bold_56pt"
        color: "#4CAF50"
        animation: "fade_in_scale"
      
      what_you_learned:
        title: "Today You Learned:"
        font: "Montserrat_SemiBold_32pt"
        
        items:
          layout: "grid_3_columns"
          
          item_1:
            icon: "🌐"
            text: "How browsers and servers communicate"
          
          item_2:
            icon: "💻"
            text: "Setting up VS Code"
          
          item_3:
            icon: "📁"
            text: "Organizing project files"
          
          item_4:
            icon: "⌨️"
            text: "Terminal commands (pwd, ls)"
          
          item_5:
            icon: "🏗️"
            text: "HTML document structure"
          
          item_6:
            icon: "🚀"
            text: "Your first webpage!"
        
        animation: "cascade_in_from_bottom"
      
      progress_bar:
        position: "bottom_third"
        style: "elegant_progress_bar"
        
        display:
          text: "1 of 130 lessons complete"
          fill: "1_percent"
          color: "green_gradient"
          animation: "fill_from_left"
      
      next_lesson_preview:
        position: "bottom_right_card"
        
        thumbnail: "lesson_2_preview_image"
        title: "Lesson 2: HTML Elements & Nesting"
        teaser: "Make your pages more interesting"
        button: "→ CONTINUE"
        style: "hover_to_enlarge"
    
    audio:
      voice_over:
        script: |
          Congratulations! You've completed Lesson 1!
          
          Today you learned how the web works, 
          set up your development environment,
          used terminal commands,
          and built your first HTML webpage.
          
          That's incredible progress for day one!
          
          In Lesson 2, we'll dive deeper into HTML elements 
          and learn how to structure more complex pages.
          
          You're on your way to becoming a web developer.
          
          See you in the next lesson!
        
        tone: "proud_congratulatory"
        emphasis: ["Congratulations", "incredible progress", "web developer"]
      
      music: "uplifting_completion_theme"
      
      sound_effect: "success_celebration_fanfare"

VIDEO_EXPORT_SETTINGS:
  resolution: "1920x1080"
  frame_rate: "30fps"
  codec: "H.264"
  bitrate: "5000_kbps"
  audio_bitrate: "320_kbps"
  format: "MP4"
  
  captions:
    enabled: true
    languages: ["English", "Spanish", "French"]
    format: "SRT_and_VTT"
    positioning: "bottom_center"
    font: "Arial_28pt"
    background: "semi_transparent_black"
  
  chapters:
    - "0:00 - Introduction"
    - "0:08 - Learning Outcomes"
    - "0:33 - Real World Connection"
    - "0:48 - Browser-Server Model"
    - "2:48 - VS Code Setup"
    - "4:18 - File System Concepts"
    - "5:18 - Creating Your Project"
    - "7:18 - Terminal Introduction"
    - "8:48 - Terminal Commands"
    - "10:18 - Writing HTML"
    - "13:18 - Opening in Browser"
    - "14:18 - Knowledge Check"
    - "15:48 - Your Challenge"
    - "16:48 - Wrap Up"
```

---

## LESSON 1: AUDITORY LEARNER VERSION

```yaml
L001_AUDITORY_LEARNER_SCRIPT:
  
  PHILOSOPHY:
    "For auditory learners, the VOICE is the primary teacher.
     Visuals are minimal and supportive. The narration is rich,
     detailed, conversational, and uses strategic repetition."
  
  SEGMENT_1_CONVERSATIONAL_OPENING:
    duration: 45_seconds
    
    visuals:
      layout: "instructor_prominent"
      
      main_view:
        type: "friendly_instructor_on_camera"
        framing: "medium_shot_chest_up"
        background: "simple_gradient_or_bookshelf"
        lighting: "warm_natural"
      
      minimal_graphics:
        lesson_number: "Lesson 1"
        position: "bottom_left_small"
        style: "subtle_unobtrusive"
    
    audio:
      PRIMARY_FOCUS: "engaging_conversational_narration"
      
      voice_over:
        script: |
          Hey there! Welcome to Lesson One. I'm so glad you're here.
          
          You know what? You're about to start an amazing journey.
          Today, we're going to talk about how the web actually works.
          
          Have you ever wondered what happens when you type a website 
          address and hit Enter? Like, really wondered? 
          
          Well, in the next few minutes, I'm going to explain it in a way 
          that makes total sense. And then - and this is the exciting part - 
          you're going to build your very first webpage. 
          
          How cool is that?
          
          Now, don't worry if you've never coded before. That's perfect.
          We're starting from the very beginning. No assumptions.
          Everything will be explained.
          
          So grab a cup of coffee or tea, get comfortable, and let's dive in.
        
        characteristics:
          tone: "warm_friendly_like_talking_to_friend"
          pacing: "conversational_natural_slower"
          pauses: "natural_thinking_pauses"
          emphasis: "excited_on_cool_parts"
          questions: "rhetorical_engaging"
      
      music: "none_during_talking" (too distracting)
      
      ambient_sound: "very_subtle_background" (barely perceptible)
  
  SEGMENT_2_STORY_BASED_EXPLANATION:
    duration: 240_seconds
    
    visuals:
      layout: "instructor_continues_with_simple_graphics"
      
      instructor: "remains_primary_focus_80_percent_screen"
      
      supporting_graphics:
        type: "simple_icons_that_appear_when_mentioned"
        style: "minimal_non_distracting"
        
        computer_icon:
          appears: "when_talking_about_browser"
          size: "small_corner_reference"
          animation: "gentle_fade_in"
        
        server_icon:
          appears: "when_talking_about_server"
          position: "opposite_corner"
          animation: "gentle_fade_in"
        
        arrow:
          appears: "when_talking_about_request_response"
          style: "simple_line_not_fancy"
      
      text_overlays:
        keywords_only: ["REQUEST", "RESPONSE", "SERVER"]
        timing: "appear_briefly_when_said"
        style: "subtle_fade_in_fade_out"
        font: "simple_readable"
    
    audio:
      PRIMARY_FOCUS: "detailed_storytelling_narration"
      
      voice_over:
        script: |
          Alright, let me tell you a story.
          
          Imagine you're at a restaurant. You're hungry, right?
          So what do you do? You look at the menu, and you tell the waiter,
          "I'd like the pasta, please."
          
          [PAUSE 2 seconds]
          
          Now, the waiter doesn't make the food. No, they write down 
          your order and take it to the kitchen. The chef in the kitchen 
          prepares your meal, and then the waiter brings it back to your table.
          
          [PAUSE 2 seconds]
          
          This is EXACTLY - and I mean exactly - how the web works.
          
          [PAUSE 1 second]
          
          Your browser - that's Google Chrome, or Firefox, or Safari, 
          or whatever you use - your browser is like you, the customer.
          
          The web server - that's a powerful computer somewhere on 
          the internet - that's like the kitchen.
          
          And the network, the internet itself, that's like the waiter, 
          carrying messages back and forth.
          
          [PAUSE 2 seconds]
          
          Let me walk you through it step by step.
          
          When you type "www.google.com" into your browser and hit Enter,
          your browser creates something called a REQUEST.
          
          A request is basically a message that says: 
          "Hey server, I want to see Google's homepage. Can you send it to me?"
          
          [PAUSE 2 seconds]
          
          That request travels through the internet - through cables, 
          through wifi, through cell towers, however you're connected - 
          it travels to Google's servers.
          
          Google has thousands of servers all over the world. 
          Your request goes to whichever one is closest or least busy.
          
          [PAUSE 2 seconds]
          
          The server receives your request. It's like the kitchen 
          receiving your order. The server thinks: 
          "Okay, they want the Google homepage. Let me find that."
          
          It looks up all the files it needs - the HTML file that 
          structures the page, the CSS file that styles it, 
          the JavaScript files that make it interactive.
          
          It gathers all of this together - think of it like plating a meal - 
          and sends it back as a RESPONSE.
          
          [PAUSE 2 seconds]
          
          The response travels back through the internet to your browser.
          
          Your browser receives all these files - the HTML, the CSS, 
          the JavaScript - and it interprets them. It reads the instructions 
          and displays the webpage on your screen.
          
          [PAUSE 2 seconds]
          
          And all of this - from the moment you hit Enter to the moment 
          you see the webpage - all of this happens in less than a second.
          
          Think about that! Your request goes across the world, potentially 
          thousands of miles, the server processes it, sends back potentially 
          millions of characters of code, and your browser interprets all 
          of that and displays a beautiful webpage... in under a second.
          
          [PAUSE 2 seconds]
          
          Pretty amazing, right?
          
          [PAUSE 1 second]
          
          So that's the fundamental model: REQUEST and RESPONSE.
          Browser requests, server responds. Over and over and over.
          Every website you've ever visited works this way.
          
          [PAUSE 2 seconds]
          
          Now, here's what we're going to do today. You're going to 
          become the chef. You're going to create webpages - the HTML, 
          the CSS, the JavaScript - that servers send out to browsers.
          
          Exciting? I think so!
        
        characteristics:
          tone: "storytelling_engaging"
          pacing: "slow_enough_to_mentally_visualize"
          pauses: "frequent_for_processing"
          emphasis: ["REQUEST", "RESPONSE", "exactly", "less than a second"]
          repetition: "key_concepts_stated_multiple_times"
          analogies: "extended_detailed_relatable"
      
      music: "none" (voice is primary)
      
      sound_effects: "minimal_or_none" (can distract from narration)
  
  SEGMENT_3_VERBAL_WALKTHROUGH_VS_CODE:
    duration: 180_seconds
    
    visuals:
      layout: "screen_recording_with_no_annotations"
      
      screen_recording:
        type: "clean_no_arrows_or_highlights"
        purpose: "secondary_reference_for_visual_confirmation"
        
        sequence:
          - vs_code_download_page
          - installation_process
          - first_launch
          - interface_tour
        
        note: "visuals support but do NOT lead - voice leads"
    
    audio:
      PRIMARY_FOCUS: "extremely_detailed_verbal_instructions"
      
      voice_over:
        script: |
          Okay, now we're going to set up your coding environment.
          We need a text editor specifically designed for writing code.
          We're going to use VS Code - Visual Studio Code.
          
          [PAUSE 2 seconds]
          
          VS Code is free, it's powerful, and it's what professional 
          developers use. So you're learning with professional tools 
          right from the start.
          
          [PAUSE 2 seconds]
          
          First, you need to download it.
          Open your web browser and go to code.visualstudio.com.
          That's code dot visualstudio dot com.
          
          [PAUSE 3 seconds]
          
          On the homepage, you'll see a big blue button that says "Download."
          Click it. The website is smart - it detects whether you're on 
          Windows, Mac, or Linux, and gives you the right version.
          
          [PAUSE 2 seconds]
          
          The file will download - it's about 80 megabytes, so it takes 
          a minute or two depending on your internet speed.
          
          [PAUSE 3 seconds]
          
          Once it's downloaded, open the file. 
          If you're on Windows, it's a .exe file. 
          If you're on Mac, it's a .dmg file.
          
          [PAUSE 2 seconds]
          
          An installation wizard will open. This is very straightforward.
          
          First screen: Accept the license agreement. Click "I accept," 
          then click "Next."
          
          [PAUSE 2 seconds]
          
          Second screen: Choose where to install. The default location 
          is fine. Just click "Next."
          
          [PAUSE 2 seconds]
          
          Third screen: This is important. You'll see several checkboxes.
          Make sure to CHECK the box that says "Add to PATH."
          This lets you open VS Code from the terminal, which we'll 
          want to do later. So check that box.
          
          [PAUSE 2 seconds]
          
          Then click "Next," and on the final screen, click "Install."
          
          [PAUSE 3 seconds]
          
          It'll take a minute to install. When it's done, click "Finish."
          
          [PAUSE 2 seconds]
          
          VS Code will open automatically. If it doesn't, you can open it 
          from your Applications folder on Mac, or your Start Menu on Windows.
          
          [PAUSE 3 seconds]
          
          Now, let me give you a quick tour of the interface.
          When you first open VS Code, you'll see the welcome screen.
          Don't worry about all the options for now.
          
          [PAUSE 2 seconds]
          
          Look at the left side of the window. You'll see a vertical bar 
          with several icons. This is called the Activity Bar.
          
          The top icon looks like two pieces of paper. That's the File Explorer.
          It shows you all the files in your project.
          
          [PAUSE 2 seconds]
          
          Below that, there's a magnifying glass - that's the Search function.
          
          Below that, a branching diagram - that's Source Control for Git.
          We'll learn about that later.
          
          Below that, a bug icon - that's the Debugger.
          
          And at the bottom, a squares icon - that's Extensions.
          
          [PAUSE 2 seconds]
          
          Don't worry about remembering all of this right now.
          We'll learn each feature when we need it.
          
          [PAUSE 2 seconds]
          
          In the center of the window, that's your Editor.
          This is where you'll write your code. Right now it's empty 
          because we haven't opened any files yet.
          
          [PAUSE 2 seconds]
          
          At the top, you have your menu bar: File, Edit, Selection, View.
          Standard menus like any other program.
          
          [PAUSE 2 seconds]
          
          And at the bottom, there's a panel that can slide up.
          That's the Terminal. We'll use that to run commands.
          
          [PAUSE 2 seconds]
          
          Okay, that's the basic layout. As we work through the lessons,
          you'll become very comfortable with VS Code.
          
          For now, just having it open is enough. Good job getting it set up!
        
        characteristics:
          pacing: "very_slow_descriptive"
          details: "every_single_step_verbalized"
          pauses: "frequent_for_processing"
          repetition: "important_points_said_twice"
          reassurance: "frequent_dont_worry_statements"
          navigation: "verbal_landmarks" (left side, top, bottom)
      
      music: "none"
      
      sound_effects: "none"
  
  [Continue with remaining segments in same audio-focused style...]
  
  KEY_CHARACTERISTICS_AUDITORY_VERSION:
    - voice_carries_90_percent_of_instruction
    - visuals_minimal_supportive_not_primary
    - detailed_verbal_descriptions
    - strategic_repetition_of_concepts
    - longer_pauses_for_mental_processing
    - conversational_engaging_tone
    - stories_and_analogies_extended
    - every_action_fully_verbalized
    - no_silent_demonstration_periods
    - friendly_encouraging_reassuring_voice

VIDEO_EXPORT_SETTINGS:
  audio_quality: "HIGHEST_PRIORITY"
  voice_clarity_enhancement: "enabled"
  noise_reduction: "aggressive"
  dynamic_range_compression: "moderate"
  silence_removal: "minimal" (preserve natural pauses)
  background_music: "none_or_extremely_subtle"
```

---

## LESSON 1: KINESTHETIC LEARNER VERSION

```yaml
L001_KINESTHETIC_LEARNER_SCRIPT:
  
  PHILOSOPHY:
    "For kinesthetic learners, DOING is learning.
     Minimize passive watching. Maximize hands-on practice.
     Quick intro, fast to action, frequent checkpoints."
  
  SEGMENT_1_IMMEDIATE_ACTION_START:
    duration: 15_seconds
    
    visuals:
      full_screen_text:
        message: "⚡ GRAB YOUR LAPTOP NOW ⚡"
        font: "Montserrat_Black_80pt"
        color: "#FF4081"
        animation: "zoom_pulse"
        
      countdown:
        text: "We start building in 10 seconds"
        style: "urgent_timer"
        countdown_from: 10
      
      action_icons:
        icons: ["💻", "⌨️", "🚀"]
        animation: "bouncing"
    
    audio:
      voice_over:
        script: |
          HEY! Open your laptop RIGHT NOW!
          This is NOT a watch-and-learn lesson.
          This is a BUILD-ALONG lesson.
          
          We're jumping in FAST.
          
          If you don't have VS Code yet, pause and install it.
          Everyone else - let's GO!
        
        tone: "energetic_urgent_coach_style"
        pacing: "fast_action_oriented"
        volume: "louder_commanding_attention"
      
      music: "high_energy_motivational"
      
      sound_effect: "air_horn_or_whistle_to_grab_attention"
  
  SEGMENT_2_ULTRA_FAST_CONCEPT_OVERVIEW:
    duration: 30_seconds
    
    visuals:
      rapid_visual_summary:
        type: "fast_paced_infographic"
        
        slide_1:
          content: "Browser → REQUEST → Server"
          duration: 3_seconds
          animation: "quick_arrow_animation"
        
        slide_2:
          content: "Server → RESPONSE → Browser"
          duration: 3_seconds
          animation: "quick_arrow_reverse"
        
        slide_3:
          content: "YOU will build what servers send"
          duration: 4_seconds
          emphasis: "YOU"
    
    audio:
      voice_over:
        script: |
          Quick concept: 
          Browser asks server for webpage - that's a REQUEST.
          Server sends webpage back - that's a RESPONSE.
          
          Today YOU build webpages.
          
          That's all you need to know. Let's BUILD!
        
        tone: "rapid_fire_no_time_to_waste"
        pacing: "fast_summary"
      
      music: "fast_tempo_driving_beat"
  
  SEGMENT_3_STEP_BY_STEP_BUILD_WITH_PAUSES:
    duration: 600_seconds (10 minutes of ACTION)
    
    structure: "PAUSE_AND_DO_FORMAT"
    
    BUILD_STEP_1_OPEN_VS_CODE:
      duration: 30_seconds_plus_pause
      
      visuals:
        instruction_card:
          text: "STEP 1: OPEN VS CODE"
          font: "Bold_72pt"
          color: "#4CAF50"
          
        visual_guide:
          show: "where_to_click"
          style: "giant_pulsing_arrow"
        
        timer:
          countdown: "30 seconds to complete this step"
          style: "urgency_inducing"
        
        checklist:
          position: "right_sidebar"
          item: "✓ VS Code open"
          status: "waiting_for_completion"
      
      audio:
        voice:
          script: |
            STEP ONE: Open VS Code. NOW!
            
            [PAUSE - Timer runs]
            
            Click your VS Code icon. 
            Waiting for it to open...
            
            [30 second pause]
            
            Got it open? Good!
          
          tone: "directive_coach"
      
      interactive:
        auto_pause: "30_seconds"
        resume_button: "✓ DONE! Next Step"
        skip_button: "Skip (not recommended)"
    
    BUILD_STEP_2_CREATE_FOLDER:
      duration: 60_seconds_plus_pause
      
      visuals:
        split_screen:
          left: "WHAT TO DO"
          right: "HOW IT SHOULD LOOK"
        
        step_by_step_visual:
          step_1: "File → Open Folder"
          step_2: "Navigate to Documents"
          step_3: "Create new folder: WebProjects"
          step_4: "Create folder inside: my-first-website"
          step_5: "Open my-first-website in VS Code"
          
          each_step:
            shows: "exact_mouse_clicks"
            highlights: "where_to_click"
            confirms: "expected_result"
      
      audio:
        voice:
          script: |
            STEP TWO: Set up your project folder.
            
            File menu. Open Folder. Documents.
            Create folder: WebProjects.
            Inside that, create: my-first-website.
            Open it in VS Code.
            
            You have 60 seconds. GO!
            
            [PAUSE 60 seconds]
            
            Done? Let's move!
          
          characteristics:
            - short_commands
            - action_verbs
            - no_lengthy_explanations
      
      progress_tracker:
        shows: "5_of_15_steps_complete"
        visual: "progress_bar_filling"
    
    BUILD_STEP_3_TO_15:
      [Similar structure for each granular action]
      
      pattern:
        - ultra_clear_instruction
        - visual_guide_showing_exactly_what_to_do
        - short_time_limit_30_to_60_seconds
        - automatic_pause
        - confirmation_checkpoint
        - immediate_next_step
      
      steps_include:
        - create_index_html
        - type_DOCTYPE
        - add_html_tags
        - add_head_section
        - add_title
        - add_body_section
        - add_h1_heading
        - add_paragraph
        - save_file
        - open_in_browser
        - see_result_CELEBRATE!
  
  SEGMENT_4_RAPID_CHALLENGES:
    duration: 300_seconds
    
    structure: "ESCALATING_MINI_CHALLENGES"
    
    CHALLENGE_1_EASY:
      task: "Change 'Hello World' to your name"
      time_limit: 30_seconds
      difficulty: "⭐"
      
      visuals:
        before_code: "<h1>Hello World</h1>"
        arrow: "👇 CHANGE THIS 👇"
        after_code: "<h1>Your Name Here</h1>"
        
        timer: "30 second countdown"
        
        success_animation:
          when_completed: "confetti_explosion"
          points_earned: "+10 XP"
          badge: "🏆 Quick Learner"
      
      audio:
        voice: "30 seconds! Change Hello World to your name! GO!"
        
        countdown_callouts:
          at_15_seconds: "Halfway!"
          at_5_seconds: "5 seconds!"
          at_completion: "NICE! +10 points!"
    
    CHALLENGE_2_MEDIUM:
      task: "Add TWO new paragraphs"
      time_limit: 90_seconds
      difficulty: "⭐⭐"
      
      hint_available: "Click if stuck"
      hint_reveals: "Syntax: <p>Your text here</p>"
      
      success: "+25 XP"
    
    CHALLENGE_3_HARDER:
      task: "Add an H2 heading AND a paragraph"
      time_limit: 120_seconds
      difficulty: "⭐⭐⭐"
      
      bonus: "Complete in under 60 seconds: +50 XP"
    
    CHALLENGE_4_CREATIVE:
      task: "Make a page about your favorite hobby"
      time_limit: 300_seconds
      difficulty: "⭐⭐⭐⭐"
      
      requirements:
        - h1_title
        - h2_subheading
        - three_paragraphs
        - all_tags_closed_correctly
      
      success: "+100 XP + Creative Badge"
  
  SEGMENT_5_TERMINAL_RAPID_PRACTICE:
    duration: 120_seconds
    
    drill_format: "TYPE_AND_SEE_IMMEDIATE_RESULT"
    
    DRILL_1_PWD:
      instruction: "Type: pwd and press Enter"
      time_limit: 15_seconds
      
      immediate_feedback:
        if_correct: "✓ Shows your location! +5 XP"
        if_typo: "Typo! Try again. p-w-d"
      
      visuals:
        typing_guide: "shows_each_key_to_press"
        result_preview: "shows_expected_output"
    
    DRILL_2_LS:
      instruction: "Type: ls and press Enter"
      time_limit: 15_seconds
      
      result: "See your files listed! +5 XP"
    
    DRILL_3_COMBO:
      instruction: "Type: pwd, then ls"
      time_limit: 30_seconds
      
      result: "Location + files! You're a terminal user now! +15 XP"
  
  SEGMENT_6_FINAL_BUILD_PROJECT:
    duration: 300_seconds
    
    project: "ABOUT ME PAGE"
    
    visuals:
      challenge_screen:
        title: "🔥 FINAL CHALLENGE 🔥"
        subtitle: "Build an About Me page from scratch"
        
        requirements_checklist:
          - "[ ] Title with your name"
          - "[ ] H1 greeting"
          - "[ ] H2: About Me"
          - "[ ] 2 paragraphs about you"
          - "[ ] H2: My Goals"
          - "[ ] 1 paragraph about your goals"
        
        time: "5 minutes"
        
        difficulty: "⭐⭐⭐"
        
        reward: "100 XP + HTML Basics Badge"
      
      progress_tracker:
        shows: "requirements_checked_off_in_real_time"
        encouragement: "2 of 6 complete - Keep going!"
      
      split_screen_option:
        left: "your_code"
        right: "reference_example_blurred"
        note: "Example available, but try yourself first!"
    
    audio:
      voice:
        script: |
          FINAL CHALLENGE!
          
          Build an About Me page. From SCRATCH.
          
          You have 5 minutes.
          
          Title: your name.
          H1: greeting.
          H2: About Me.
          Two paragraphs.
          H2: My Goals.
          One paragraph about your goals.
          
          Use everything you learned.
          
          Your time starts... NOW!
          
          [Timer runs]
          
          [At 3 minutes]: Halfway! Keep going!
          
          [At 1 minute]: One minute left! Finish strong!
          
          [At completion]: YES! You built a webpage from scratch!
        
        tone: "intense_motivating_coach"
        energy: "high_throughout"
      
      music: "fast_tempo_motivational_epic"
  
  SEGMENT_7_CELEBRATION_AND_STATS:
    duration: 30_seconds
    
    visuals:
      achievement_screen:
        style: "game_completion_screen"
        
        heading: "🏆 LESSON 1 CRUSHED! 🏆"
        
        stats:
          - "Total XP earned: XXX"
          - "Challenges completed: X/X"
          - "Time: XX:XX"
          - "HTML lines written: XX"
        
        badges_earned:
          - "HTML Basics ⭐"
          - "Quick Learner 🏃"
          - "Terminal User 💻"
        
        level_up:
          from: "Beginner Level 0"
          to: "Beginner Level 1"
          animation: "level_up_flash"
        
        next_challenge:
          text: "→ Lesson 2: More HTML Elements"
          button: "CONTINUE"
    
    audio:
      voice: "YOU DID IT! You BUILT a webpage! You earned XXX points!
             You're Level 1 now! Ready for Lesson 2? LET'S GO!"
      
      music: "triumphant_victory_theme"
      
      sound_effects: "level_up_sound_achievement_unlocked"

VIDEO_EXPORT_SETTINGS:
  interaction_points: "MAXIMUM"
  auto_pause_enforcement: "enabled"
  skip_prevention: "moderate" (allow skipping but discourage)
  practice_mode: "repeatable_sections_enabled"
  gamification_elements: "fully_enabled"
  pacing: "fast_with_frequent_action"
```

---

This is the complete specification for Lesson 1 across all three major learning styles. Each version teaches the same content but delivers it in a fundamentally different way optimized for how that learner type processes information best.

**Key Differences Demonstrated:**

- **Visual:** Diagram-heavy, animated explanations, strong visual organization
- **Auditory:** Story-driven, detailed verbal explanations, minimal visuals
- **Kinesthetic:** Action-first, hands-on building, gamified challenges

Would you like me to now continue with Lesson 2 in the same comprehensive format?