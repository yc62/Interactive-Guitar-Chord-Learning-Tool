"""
CS 108 - Final Project

Interactive Guitar Chord Learning Tool

This module is to make an interactive guitar chord learning application using a GUI.
It allows users to select a chord, visualize the chord diagram, hear the chord sound,
and see suggested chord progressions.

@author: John Cho (yc62) and my Tutor
@date: Spring, 2025
"""

from guizero import App, Text, PushButton, Combo, Box, Drawing, info, yesno
from audioplayer import AudioPlayer

class GuitarChordApp:
    """A class for making a guitar chord learning app

    Attributes
    ----------
    chords : dict
        the chord names and their string positions
    fingering : dict
        the finger numbers for each chord
    progressions : dict
        a few popular chord progressions
    app : App
        the main app window
    fingers_box : Drawing
        shows the meaning of each finger number
    chord_canvas : Drawing
        draws the chord diagram
    chord_selector : Combo
        a menu selection for picked chords
    status_text : Text
        shows what chord is currently selected
    play_btn : PushButton
        button to play the chord sound
    progression_btn : PushButton
        button to show a chord progression
    extra_info : Text
        shows extra information like progressions

    Methods
    -------
    draw_chord()
        draw the diagram for the selected chord
    play_chord()
        play the sound of the selected chord
    show_progression()
        show a chord progression
    run()
        start the app
    """
    
    def __init__(self):
        """Initialize the application with GUI and chord data

        Parameters:
        self

        Returns:
        None
        """
        # Each chord has 6 positions to fit with six strings of guitar.
        # "x" means muting the string or not playing that string, 0 means open string, others are fret numbers.
        self.chords = {
            # Basic Major chords
            "A Major": ["x", 0, 2, 2, 2, 0],
            "B Major": ["x", 2, 4, 4, 4, 2],
            "C Major": ["x", 3, 2, 0, 1, 0],
            "D Major": ["x", "x", 0, 2, 3, 2],
            "E Major": [0, 2, 2, 1, 0, 0],
            "F Major": ["x", 3, 3, 2, 1, 1],
            "G Major": [3, 2, 0, 0, 0, 3],

            # Basic Minor chords
            "A Minor": ["x", 0, 2, 2, 1, 0],
            "B Minor": ["x", 2, 4, 4, 3, 2],
            "C# Minor": ["x", 4, 6, 6, 5, 4],
            "D Minor": ["x", "x", 0, 2, 3, 1],
            "E Minor": [0, 2, 2, 0, 0, 0],
            "F# Minor": [2, 4, 4, 2, 2, 2],
            "G# Minor": [4, 6, 6, 4, 4, 4]
        }

        # Fingering guide to show which finger to use on each string
        self.fingering = {
            "A Major": [Nonezz, None, 2, 3, 4, None],
            "B Major": [None, 1, 3, 4, 5, 1],
            "C Major": [None, 3, 2, None, 1, None],
            "D Major": [None, None, None, 1, 3, 2],
            "E Major": [None, 2, 3, 1, None, None],
            "F Major": [1, 3, 4, 2, 1, 1],
            "G Major": [3, 2, None, None, None, 4],
            "A Minor": [None, None, 2, 3, 1, None],
            "B Minor": [None, 1, 3, 4, 2, 1],
            "C# Minor": [1, 3, 4, 2, 1, 1],
            "D Minor": [None, None, None, 2, 3, 1],
            "E Minor": [None, 2, 3, None, None, None],
            "F# Minor": [1, 3, 4, 1, 1, 1],
            "G# Minor": [1, 3, 4, 1, 1, 1]
        }

        # Common chord progressions
        self.progressions = {
            "A Major": "A - F#m - D - E",
            "C Major": "C - G - Am - F",
            "D Major": "D - A - Bm - G",
            "E Major": "E - C#m - A - B",
            "G Major": "G - Em - C - D",
        }

        """App setup"""
        self.app = App("Guitar Chord Learning Tool", width=1600, height=900)
        Text(self.app, "Welcome to Guitar Chord Learning App!", size=16, font="Calibri", color="darkblue")

        # Layout for diagram and chord selection
        layout = Box(self.app, layout="grid")
        
        
        # Add an encouraging sentence
        Text(layout, "🎸 This is where your Guitar Journey Begins!",
             size=12, color="purple", grid=[0, 0, 2, 1])

        # Left section: Shows meaning of finger numbers
        self.fingers_box = Drawing(layout, width=150, height=250, grid=[0, 1])
        self.fingers_box.rectangle(5, 5, 130, 180, color="white", outline=True)
        self.fingers_box.text(20, 20, "Fingers Guide", size=12)
        self.fingers_box.text(20, 60, "1 = Index", size=10)
        self.fingers_box.text(20, 90, "2 = Middle", size=10)
        self.fingers_box.text(20, 120, "3 = Ring", size=10)
        self.fingers_box.text(20, 150, "4 = Pinky", size=10)

        # Right section: Chord diagram canvas
        self.chord_canvas = Drawing(layout, width=350, height=250, grid=[1, 1])

        # Bottom section: Show options for actions
        control_box = Box(self.app, layout="grid")
        Text(control_box, "Choose a Chord:", grid=[0, 0], color="red")
        self.chord_selector = Combo(control_box, options=list(self.chords.keys()), selected=None, grid=[1, 0])

        
        self.status_text = Text(self.app, "", size=12, color="green")
        self.draw_btn = PushButton(self.app, text="Draw Chord Diagram", command=self.draw_chord, width=20, height=2)
        self.play_btn = PushButton(self.app, text="▶ Play Sound", enabled=False)
        self.extra_info = Text(self.app, "", size=11)
        self.progression_btn = PushButton(self.app, text="🎶 Suggest Progression", enabled=False)
        self.tips_btn = PushButton(self.app, text="💡 Learning Tips", command=self.show_learning_tips)
        self.exit_btn = PushButton(self.app, text="❌ Exit App", command=self.app.destroy)
        
        # Connect buttons to methods
        self.play_btn.when_clicked = self.play_chord
        self.progression_btn.when_clicked = self.show_progression
        self.check_tuning()
        
    def draw_chord(self):
        """Draws the guitar chord diagram on the GUI based on the selected chord.

        Parameters:
            self: GuitarChordApp class

        Returns:
            None
        """
        chord = str(self.chord_selector.value)
        if chord:
            self.chord_canvas.clear()

            positions = self.chords[chord]
            fingers = self.fingering.get(chord, [None]*6)

            # Draw vertical lines for strings
            for i in range(6):
                x = 30 + i*50
                self.chord_canvas.line(x, 20, x, 220, color="black")

            # Draw horizontal lines for frets
            for j in range(5):
                y = 20 + j*50
                self.chord_canvas.line(30, y, 280, y, color="black")

            # Draw notes for finger positions
            for i in range(6):
                fret = positions[i]
                if isinstance(fret, int) and fret > 0:
                    x = 30 + i*50
                    y = int(20 + (fret - 0.5) * 50)
                    self.chord_canvas.oval(x-7, y-7, x+7, y+7, color="lightblue")
                    finger = fingers[i]
                    if finger is not None:
                        self.chord_canvas.text(x-4, y-7, str(finger), size=10)

            self.status_text.value = f"Showing {chord}"
            self.play_btn.enable()
            self.progression_btn.enable()
        else:
            self.chord_canvas.clear()
            self.status_text.value = ""
            self.play_btn.disable()
            self.progression_btn.disable()

    def play_chord(self):
        """Plays the sound file for the selected guitar chord.

        Parameters:
            self: GuitarChordApp class

        Returns:
            None
        """
        
        #Citation for audioplayer: https://pypi.org/project/audioplayer/
        chord = self.chord_selector.value
        AudioPlayer(f"{chord.replace(' ', '_')}.wav").play(block=True)

    def show_progression(self):
        """Displays a suggested chord progression based on the selected chord.

        Parameters:
            self: GuitarChordApp class

        Returns:
            None
        """
        chord = self.chord_selector.value
        self.extra_info.value = "Progression: " + self.progressions.get(chord, "Chord progression is not available for this chord.")

    def show_learning_tips(self):
        """Displays a popup with step-by-step guide on how to practice guitar chords.

        Parameters:
            self: GuitarChordApp class instance

        Returns:
            None
        """
        tips = (
            "🎸 How to Practice Guitar Chords:\n\n\n"
            "Step 1. Start with these chords: G, Em, C, D\n\n"
            "Step 2. Aim to get that full sound without buzzing\n\n"
            "Step 3. Learn to hold tight and accurate\n\n"
            "Step 4. Practice transitions for these chords\n\n"
            "Step 5. Memorize how to hold these chords without looking\n\n"
            "Step 6. Try learing songs that uses these chords like Im Yours by Jason Mraz\n\n"
            "Step 7. Try out other easy chords\n\n"
            "Step 8. Master transition between C, A, G, E, D chords smoothly before moving onto barre chords\n\n"
            "Step 9. Repeat from step 1 but with chord progression that has barre chords\n\n"
            "Step 10. Practice chords finger positioning daily\n"
        )
        info("💡 Practice Tips", tips)
        
    def check_tuning(self):
        """Ask user if they tuned their guitar and provide info if not.
        
        Parameters:
            self: GuitarChordApp class instance
        
        Returns:
            None
        """
        # Citation for info and yesno: https://lawsie.github.io/guizero/alerts/
        tuned = yesno("Guitar Tuning Check", "🎸 Did you tune your guitar to standard E-A-D-G-B-e?")
        if not tuned:
            info("How to Tune", "Standard tuning from low to high string is:\nE - A - D - G - B - e\n\nUse a tuner or app to match each string.")

    def run(self):
        """Start the application main loop.

        Parameters:
            self: GuitarChordApp class

        Returns:
            None
        """
        self.app.display()


# Create and run the application
if __name__ == "__main__":
    guitar_app = GuitarChordApp()
    guitar_app.run()