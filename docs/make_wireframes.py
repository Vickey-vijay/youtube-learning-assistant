"""Hand-drawn wireframes of the three main screens. Run: python docs/make_wireframes.py"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.join(os.path.dirname(__file__), "diagrams")


def frame(title):
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 56); ax.axis("off")
    ax.add_patch(FancyBboxPatch((1, 1), 98, 54, boxstyle="square,pad=0.1", fc="white", ec="black", lw=2))
    ax.add_patch(FancyBboxPatch((1, 1), 24, 54, boxstyle="square,pad=0.1", fc="#f0f2f6", ec="black", lw=1.5))
    ax.text(13, 51, "YouTube link", ha="center", weight="bold", fontsize=11)
    ax.add_patch(FancyBboxPatch((4, 41), 18, 5, boxstyle="square,pad=0.1", fc="white", ec="black"))
    ax.text(5, 43.5, "https://youtu.be/...", va="center", fontsize=8, color="gray")
    ax.add_patch(FancyBboxPatch((4, 34), 18, 5, boxstyle="round,pad=0.2", fc="#ffb3b3", ec="black"))
    ax.text(13, 36.5, "Load video", ha="center", va="center", fontsize=9, color="black")
    ax.add_patch(FancyBboxPatch((4, 10), 18, 18, boxstyle="square,pad=0.1", fc="#cccccc", ec="black"))
    ax.text(13, 19, "video player", ha="center", color="black", fontsize=8)
    ax.text(30, 50, "Learn from any YouTube video", fontsize=14, weight="bold")
    ax.text(30, 46, "Paste a link, get a summary, then chat with the video.", fontsize=9, color="gray")
    ax.text(50, 53.5, title, ha="center", fontsize=9, style="italic", color="#a02020")
    return fig, ax


def tabs(ax, active):
    for i, t in enumerate(["Summary", "Chat with the video", "Quiz", "Flashcards"]):
        x = 30 + i * 17
        ax.add_patch(FancyBboxPatch((x, 38), 15.5, 5, boxstyle="square,pad=0.1", fc="#d5f2d0" if i == active else "white", ec="black"))
        ax.text(x + 7.75, 40.5, t, ha="center", va="center", fontsize=8.5)


with plt.xkcd(scale=0.5, length=90, randomness=1.2):
    fig, ax = frame("Screen 1: start screen")
    ax.add_patch(FancyBboxPatch((30, 28), 66, 9, boxstyle="round,pad=0.3", fc="#dbeafe", ec="black"))
    ax.text(63, 32.5, "Paste a YouTube link in the sidebar and press Load video to begin.", ha="center", va="center", fontsize=9)
    fig.savefig(os.path.join(OUT, "fig19_screen_start.png"), dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)

    fig, ax = frame("Screen 2: summary tab")
    tabs(ax, 0)
    for i, w in enumerate([60, 55, 62, 48, 58]):
        ax.add_patch(FancyBboxPatch((32, 32 - i * 4.5), 3, 1.6, boxstyle="round,pad=0.1", fc="black", ec="black"))
        ax.plot([37, 37 + w * 0.9], [32.8 - i * 4.5] * 2, color="gray", lw=4, solid_capstyle="round")
    ax.add_patch(FancyBboxPatch((30, 4), 66, 5, boxstyle="square,pad=0.1", fc="#f0f2f6", ec="black"))
    ax.text(33, 6.5, "> Full transcript", va="center", fontsize=9)
    fig.savefig(os.path.join(OUT, "fig20_screen_summary.png"), dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)

    fig, ax = frame("Screen 3: chat tab")
    tabs(ax, 1)
    ax.add_patch(FancyBboxPatch((62, 31), 34, 5, boxstyle="round,pad=0.3", fc="#e8e8ff", ec="black"))
    ax.text(79, 33.5, "What is hardware?", ha="center", va="center", fontsize=9)
    ax.add_patch(FancyBboxPatch((30, 17), 52, 11, boxstyle="round,pad=0.3", fc="#fff2b3", ec="black"))
    ax.text(56, 22.5, "Hardware is any physical part of a computer,\nboth inside and outside the case ...", ha="center", va="center", fontsize=9)
    ax.add_patch(FancyBboxPatch((30, 4), 66, 6, boxstyle="round,pad=0.3", fc="white", ec="black"))
    ax.text(33, 7, "Ask anything about the video", va="center", fontsize=9, color="gray")
    fig.savefig(os.path.join(OUT, "fig21_screen_chat.png"), dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)

    fig, ax = frame("Screen 4: quiz tab")
    tabs(ax, 2)
    ax.text(31, 33, "Q1. What is the primary definition of a computer?", fontsize=9, weight="bold")
    for i, t in enumerate(["A machine used only for browsing the internet", "An electronic device that manipulates information", "A monitor and keyboard only", "A network storage system"]):
        ax.add_patch(plt.Circle((33, 28 - i * 4), 1, fc="#6bcB77" if i == 1 else "white", ec="black"))
        ax.text(36, 28 - i * 4, t, va="center", fontsize=8.5)
    ax.add_patch(FancyBboxPatch((30, 5), 66, 5, boxstyle="round,pad=0.2", fc="#d5f2d0", ec="black"))
    ax.text(33, 7.5, "Correct. The text defines a computer as a device that manipulates information.", va="center", fontsize=8.5)
    fig.savefig(os.path.join(OUT, "fig22_screen_quiz.png"), dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)
print("wireframes done")
