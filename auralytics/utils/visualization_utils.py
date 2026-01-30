"""
Visualization Utilities
Functions for creating forensic visualizations, graphs, and timeline plots
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
import librosa.display
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import json


class ForensicVisualizer:
    """
    Creates visualizations for forensic audio analysis including
    waveforms, spectrograms, timeline graphs, and comparison plots
    """
    
    def __init__(self, output_dir: str = "outputs/graphs", dpi: int = 300):
        """
        Initialize ForensicVisualizer
        
        Args:
            output_dir: Directory to save visualizations
            dpi: Resolution for saved figures
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.dpi = dpi
        
        # Color scheme
        self.colors = {
            "authentic": "#2ecc71",  # Green
            "tampered": "#e74c3c",  # Red
            "uncertain": "#f39c12",  # Orange
            "waveform": "#3498db",  # Blue
            "reference": "#9b59b6",  # Purple
        }
    
    def plot_waveform(self, audio: np.ndarray, sr: int, title: str = "Audio Waveform",
                     save_path: Optional[str] = None) -> Figure:
        """
        Plot audio waveform
        
        Args:
            audio: Audio data
            sr: Sample rate
            title: Plot title
            save_path: Path to save figure (optional)
            
        Returns:
            Matplotlib Figure object
        """
        fig, ax = plt.subplots(figsize=(12, 4))
        
        time = np.arange(len(audio)) / sr
        ax.plot(time, audio, color=self.colors["waveform"], linewidth=0.5)
        ax.set_xlabel("Time (seconds)")
        ax.set_ylabel("Amplitude")
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        return fig
    
    def plot_spectrogram(self, audio: np.ndarray, sr: int, title: str = "Spectrogram",
                        save_path: Optional[str] = None) -> Figure:
        """
        Plot spectrogram
        
        Args:
            audio: Audio data
            sr: Sample rate
            title: Plot title
            save_path: Path to save figure (optional)
            
        Returns:
            Matplotlib Figure object
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        D = librosa.amplitude_to_db(np.abs(librosa.stft(audio)), ref=np.max)
        img = librosa.display.specshow(D, sr=sr, x_axis='time', y_axis='hz', ax=ax, cmap='viridis')
        
        ax.set_title(title)
        fig.colorbar(img, ax=ax, format='%+2.0f dB')
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        return fig
    
    def plot_tampering_timeline(self, audio: np.ndarray, sr: int, 
                               tampering_segments: List[Dict[str, Any]],
                               title: str = "Tampering Detection Timeline",
                               save_path: Optional[str] = None) -> Figure:
        """
        Plot timeline showing tampered vs authentic segments
        
        Args:
            audio: Audio data
            sr: Sample rate
            tampering_segments: List of dicts with 'start', 'end', 'confidence', 'label'
            title: Plot title
            save_path: Path to save figure (optional)
            
        Returns:
            Matplotlib Figure object
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
        
        # Plot waveform
        time = np.arange(len(audio)) / sr
        ax1.plot(time, audio, color=self.colors["waveform"], linewidth=0.5, alpha=0.7)
        ax1.set_ylabel("Amplitude")
        ax1.set_title(title)
        ax1.grid(True, alpha=0.3)
        
        # Highlight tampered regions on waveform
        for segment in tampering_segments:
            start_time = segment['start']
            end_time = segment['end']
            label = segment['label']
            
            color = self.colors["tampered"] if label == "tampered" else self.colors["authentic"]
            ax1.axvspan(start_time, end_time, alpha=0.3, color=color)
        
        # Plot confidence timeline
        for segment in tampering_segments:
            start_time = segment['start']
            end_time = segment['end']
            confidence = segment['confidence']
            label = segment['label']
            
            color = self.colors["tampered"] if label == "tampered" else self.colors["authentic"]
            ax2.barh(0, end_time - start_time, left=start_time, height=confidence, 
                    color=color, alpha=0.7, edgecolor='black', linewidth=0.5)
        
        ax2.set_xlabel("Time (seconds)")
        ax2.set_ylabel("Confidence")
        ax2.set_ylim(0, 1.0)
        ax2.set_title("Tampering Confidence Score")
        ax2.grid(True, alpha=0.3, axis='x')
        
        # Legend
        authentic_patch = mpatches.Patch(color=self.colors["authentic"], label='Authentic')
        tampered_patch = mpatches.Patch(color=self.colors["tampered"], label='Tampered')
        ax2.legend(handles=[authentic_patch, tampered_patch], loc='upper right')
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        return fig
    
    def plot_speaker_comparison(self, reference_features: np.ndarray, 
                               evidence_features: np.ndarray,
                               similarity_score: float,
                               title: str = "Speaker Voice Comparison",
                               save_path: Optional[str] = None) -> Figure:
        """
        Plot comparison between reference and evidence voice features
        
        Args:
            reference_features: Reference speaker features (e.g., MFCC)
            evidence_features: Evidence speaker features
            similarity_score: Similarity score between speakers
            title: Plot title
            save_path: Path to save figure (optional)
            
        Returns:
            Matplotlib Figure object
        """
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Reference MFCC
        img1 = axes[0, 0].imshow(reference_features, aspect='auto', origin='lower', cmap='viridis')
        axes[0, 0].set_title("Reference Speaker Features")
        axes[0, 0].set_ylabel("MFCC Coefficients")
        axes[0, 0].set_xlabel("Time Frames")
        fig.colorbar(img1, ax=axes[0, 0])
        
        # Evidence MFCC
        img2 = axes[0, 1].imshow(evidence_features, aspect='auto', origin='lower', cmap='viridis')
        axes[0, 1].set_title("Evidence Speaker Features")
        axes[0, 1].set_ylabel("MFCC Coefficients")
        axes[0, 1].set_xlabel("Time Frames")
        fig.colorbar(img2, ax=axes[0, 1])
        
        # Feature distribution comparison
        ref_mean = np.mean(reference_features, axis=1)
        ev_mean = np.mean(evidence_features, axis=1)
        
        x = np.arange(len(ref_mean))
        width = 0.35
        
        axes[1, 0].bar(x - width/2, ref_mean, width, label='Reference', color=self.colors["reference"], alpha=0.7)
        axes[1, 0].bar(x + width/2, ev_mean, width, label='Evidence', color=self.colors["waveform"], alpha=0.7)
        axes[1, 0].set_xlabel("MFCC Coefficient")
        axes[1, 0].set_ylabel("Mean Value")
        axes[1, 0].set_title("Feature Distribution Comparison")
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        # Similarity score gauge
        axes[1, 1].axis('off')
        
        # Create a simple gauge
        theta = np.linspace(0, np.pi, 100)
        r = 1
        x_arc = r * np.cos(theta)
        y_arc = r * np.sin(theta)
        
        axes[1, 1].plot(x_arc, y_arc, 'k-', linewidth=2)
        axes[1, 1].fill_between(x_arc, 0, y_arc, alpha=0.2, color='gray')
        
        # Color code the gauge
        if similarity_score >= 0.75:
            color = self.colors["authentic"]
            verdict = "MATCH"
        elif similarity_score >= 0.5:
            color = self.colors["uncertain"]
            verdict = "UNCERTAIN"
        else:
            color = self.colors["tampered"]
            verdict = "NO MATCH"
        
        # Draw needle
        angle = np.pi * (1 - similarity_score)
        needle_x = [0, r * 0.9 * np.cos(angle)]
        needle_y = [0, r * 0.9 * np.sin(angle)]
        axes[1, 1].plot(needle_x, needle_y, color=color, linewidth=3)
        axes[1, 1].plot(0, 0, 'ko', markersize=10)
        
        # Add text
        axes[1, 1].text(0, -0.3, f"Similarity: {similarity_score:.2%}", 
                       ha='center', fontsize=14, fontweight='bold')
        axes[1, 1].text(0, -0.5, verdict, ha='center', fontsize=16, 
                       fontweight='bold', color=color)
        
        axes[1, 1].set_xlim(-1.2, 1.2)
        axes[1, 1].set_ylim(-0.7, 1.2)
        axes[1, 1].set_aspect('equal')
        
        fig.suptitle(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        return fig
    
    def plot_confidence_map(self, time_points: np.ndarray, confidence_scores: np.ndarray,
                           title: str = "Authenticity Confidence Map",
                           save_path: Optional[str] = None) -> Figure:
        """
        Plot confidence scores over time
        
        Args:
            time_points: Time points in seconds
            confidence_scores: Confidence scores (0-1)
            title: Plot title
            save_path: Path to save figure (optional)
            
        Returns:
            Matplotlib Figure object
        """
        fig, ax = plt.subplots(figsize=(12, 5))
        
        # Color code by confidence level
        colors = []
        for score in confidence_scores:
            if score >= 0.7:
                colors.append(self.colors["authentic"])
            elif score >= 0.4:
                colors.append(self.colors["uncertain"])
            else:
                colors.append(self.colors["tampered"])
        
        ax.scatter(time_points, confidence_scores, c=colors, s=50, alpha=0.6, edgecolors='black', linewidth=0.5)
        ax.plot(time_points, confidence_scores, 'k-', alpha=0.3, linewidth=1)
        
        # Add threshold lines
        ax.axhline(y=0.7, color=self.colors["authentic"], linestyle='--', alpha=0.5, label='High Confidence')
        ax.axhline(y=0.4, color=self.colors["uncertain"], linestyle='--', alpha=0.5, label='Low Confidence')
        
        ax.set_xlabel("Time (seconds)")
        ax.set_ylabel("Authenticity Confidence")
        ax.set_title(title)
        ax.set_ylim(0, 1.0)
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        return fig
    
    def close_all(self):
        """Close all matplotlib figures"""
        plt.close('all')

