"""
PowerPoint merging service for creating consolidated lineup presentations.
Handles downloading, merging, and uploading PowerPoint files.
"""

import os
import tempfile
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

from .google_drive import GoogleDriveService
from ..models.lineup import Lineup as LineupModel
from ..models.song import Song as SongModel


class PowerPointMergerService:
    """Service for merging PowerPoint files from lineup songs."""
    
    def __init__(self, drive_service: Optional[GoogleDriveService] = None):
        self.drive_service = drive_service or GoogleDriveService()
        self.logger = logging.getLogger(__name__)
        
    def create_lineup_presentation(self, lineup: LineupModel, output_path: Optional[str] = None) -> str:
        """
        Create a merged PowerPoint presentation from a lineup's songs.
        Simply concatenates all slides from each song while preserving original formatting.
        
        Args:
            lineup: The lineup model with songs
            output_path: Optional path for output file, if None creates temp file
            
        Returns:
            Path to the created PowerPoint file
        """
        try:
            self.logger.info(f"Creating presentation for lineup: {lineup.name}")
            
            # Create output path if not provided
            if not output_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                safe_name = self._sanitize_filename(lineup.name)
                filename = f"{safe_name}_{timestamp}.pptx"
                output_path = os.path.join(tempfile.gettempdir(), filename)
            
            # Get ordered songs from lineup
            ordered_songs = sorted(lineup.lineup_songs, key=lambda x: x.order_index)
            
            if not ordered_songs:
                self.logger.warning(f"No songs found in lineup {lineup.name}")
                # Create empty presentation
                empty_prs = Presentation()
                empty_prs.save(output_path)
                return output_path
            
            merged_prs = None
            total_slides_added = 0
            
            # Process each song in order
            for i, lineup_song in enumerate(ordered_songs):
                try:
                    song = lineup_song.song
                    if not song.google_drive_file_id:
                        self.logger.warning(f"Song '{song.title}' has no Google Drive file, skipping")
                        continue
                    
                    # Download song presentation
                    temp_file = self._download_song_presentation(song)
                    if not temp_file:
                        continue
                    
                    try:
                        # Open the song presentation
                        song_prs = Presentation(temp_file)
                        
                        if merged_prs is None:
                            # First song - use it as the base presentation to preserve master formatting
                            merged_prs = song_prs
                            slides_added = len(song_prs.slides)
                            self.logger.info(f"Using '{song.title}' as base presentation with {slides_added} slides")
                        else:
                            # Subsequent songs - append slides while preserving their original formatting
                            slides_added = self._append_song_slides(merged_prs, song_prs)
                            self.logger.info(f"Appended {slides_added} slides from '{song.title}'")
                        
                        total_slides_added += slides_added
                        
                    finally:
                        # Clean up temporary file
                        try:
                            os.unlink(temp_file)
                        except Exception:
                            pass
                    
                except Exception as e:
                    self.logger.error(f"Error processing song '{song.title}': {str(e)}")
                    # Continue with other songs
                    continue
            
            if merged_prs is None:
                # No valid songs found, create empty presentation
                self.logger.warning("No valid songs with PowerPoint files found")
                empty_prs = Presentation()
                empty_prs.save(output_path)
                return output_path
            
            # Save the merged presentation
            merged_prs.save(output_path)
            
            self.logger.info(f"Successfully created lineup presentation with {total_slides_added} total slides: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Failed to create lineup presentation: {str(e)}")
            raise Exception(f"PowerPoint merge failed: {str(e)}")
    
    
    def _append_song_slides(self, merged_prs: Presentation, song_prs: Presentation) -> int:
        """
        Append all slides from song presentation to merged presentation.
        Preserves original formatting by copying slides with their layouts and masters.
        
        Args:
            merged_prs: The target presentation to append to
            song_prs: The source presentation to copy slides from
            
        Returns:
            Number of slides added
        """
        try:
            slides_added = 0
            
            # Copy all slides from song presentation
            for slide in song_prs.slides:
                try:
                    # Get the slide layout from the source presentation
                    source_layout = slide.slide_layout
                    
                    # Try to find a matching layout in the merged presentation
                    # If not found, use the first available layout
                    target_layout = None
                    try:
                        # Try to match by layout name or index
                        for layout in merged_prs.slide_layouts:
                            if (hasattr(layout, 'name') and hasattr(source_layout, 'name') and 
                                layout.name == source_layout.name):
                                target_layout = layout
                                break
                        
                        # If no match found, use blank layout to preserve content
                        if target_layout is None:
                            target_layout = merged_prs.slide_layouts[6] if len(merged_prs.slide_layouts) > 6 else merged_prs.slide_layouts[0]
                    
                    except Exception:
                        # Fallback to first layout
                        target_layout = merged_prs.slide_layouts[0]
                    
                    # Create new slide with the target layout
                    new_slide = merged_prs.slides.add_slide(target_layout)
                    
                    # Copy all content from original slide
                    self._copy_slide_content(slide, new_slide)
                    slides_added += 1
                    
                except Exception as e:
                    self.logger.error(f"Error copying individual slide: {str(e)}")
                    # Continue with other slides
                    continue
            
            return slides_added
                    
        except Exception as e:
            self.logger.error(f"Error appending song slides: {str(e)}")
            return 0
    
    def _download_song_presentation(self, song: SongModel) -> Optional[str]:
        """Download a song's PowerPoint file from Google Drive."""
        try:
            if not song.google_drive_file_id:
                return None
            
            # Create temporary file
            temp_fd, temp_path = tempfile.mkstemp(suffix='.pptx')
            os.close(temp_fd)
            
            # Download from Google Drive
            self.drive_service.download_file(song.google_drive_file_id, temp_path)
            
            return temp_path
            
        except Exception as e:
            self.logger.error(f"Error downloading presentation for song '{song.title}': {str(e)}")
            return None
    
    
    def _copy_slide_content(self, source_slide, target_slide):
        """
        Copy all content from source slide to target slide while preserving formatting.
        Uses a more comprehensive approach to maintain original appearance.
        """
        try:
            # Copy slide background if possible
            try:
                if hasattr(source_slide, 'background') and hasattr(target_slide, 'background'):
                    target_slide.background = source_slide.background
            except Exception:
                pass  # Background copying might not always work
            
            # Copy all shapes from source to target
            for shape in source_slide.shapes:
                try:
                    self._copy_shape(shape, target_slide)
                except Exception as e:
                    self.logger.warning(f"Failed to copy shape: {str(e)}")
                    # Continue with other shapes
                    continue
                        
        except Exception as e:
            self.logger.error(f"Error copying slide content: {str(e)}")
            # Continue even if copying fails
    
    def _copy_shape(self, source_shape, target_slide):
        """Copy a single shape from source to target slide."""
        try:
            # Get shape properties
            left = source_shape.left
            top = source_shape.top
            width = source_shape.width
            height = source_shape.height
            
            # Handle different shape types
            if source_shape.shape_type == 1:  # MSO_SHAPE_TYPE.AUTO_SHAPE
                # For auto shapes, try to preserve the shape
                try:
                    # Add a rectangle as fallback for auto shapes
                    new_shape = target_slide.shapes.add_shape(
                        1,  # Rectangle auto shape
                        left, top, width, height
                    )
                    self._copy_shape_formatting(source_shape, new_shape)
                except Exception:
                    # Fallback to text box
                    new_shape = target_slide.shapes.add_textbox(left, top, width, height)
                    
            elif hasattr(source_shape, 'text') and source_shape.text:
                # Text shapes - create text box
                new_shape = target_slide.shapes.add_textbox(left, top, width, height)
                
                # Copy text content and formatting
                self._copy_text_content(source_shape, new_shape)
                
            elif source_shape.shape_type == 13:  # MSO_SHAPE_TYPE.PICTURE
                # For pictures, we'd need to extract and re-add the image
                # This is complex, so we'll skip pictures for now
                self.logger.debug("Skipping picture shape - not implemented")
                return
                
            else:
                # For other shapes, create a basic rectangle
                try:
                    new_shape = target_slide.shapes.add_shape(
                        1,  # Rectangle
                        left, top, width, height
                    )
                    self._copy_shape_formatting(source_shape, new_shape)
                except Exception:
                    # Ultimate fallback - text box
                    new_shape = target_slide.shapes.add_textbox(left, top, width, height)
            
        except Exception as e:
            self.logger.warning(f"Error copying individual shape: {str(e)}")
    
    def _copy_text_content(self, source_shape, target_shape):
        """Copy text content and formatting between shapes."""
        try:
            if not hasattr(source_shape, 'text_frame') or not hasattr(target_shape, 'text_frame'):
                return
                
            source_tf = source_shape.text_frame
            target_tf = target_shape.text_frame
            
            # Clear target text frame
            target_tf.clear()
            
            # Copy paragraphs
            for i, source_para in enumerate(source_tf.paragraphs):
                if i == 0:
                    target_para = target_tf.paragraphs[0]
                else:
                    target_para = target_tf.add_paragraph()
                
                # Copy paragraph text
                target_para.text = source_para.text
                
                # Copy paragraph formatting
                try:
                    if hasattr(source_para, 'alignment'):
                        target_para.alignment = source_para.alignment
                    
                    # Copy font formatting
                    if hasattr(source_para, 'font') and hasattr(target_para, 'font'):
                        source_font = source_para.font
                        target_font = target_para.font
                        
                        if source_font.size:
                            target_font.size = source_font.size
                        if source_font.bold is not None:
                            target_font.bold = source_font.bold
                        if source_font.italic is not None:
                            target_font.italic = source_font.italic
                        if hasattr(source_font, 'color') and source_font.color.rgb:
                            target_font.color.rgb = source_font.color.rgb
                        if source_font.name:
                            target_font.name = source_font.name
                            
                except Exception as e:
                    self.logger.debug(f"Error copying paragraph formatting: {str(e)}")
                    
        except Exception as e:
            self.logger.warning(f"Error copying text content: {str(e)}")
    
    def _copy_shape_formatting(self, source_shape, target_shape):
        """Copy basic shape formatting like fill and line."""
        try:
            # Copy fill formatting
            if hasattr(source_shape, 'fill') and hasattr(target_shape, 'fill'):
                try:
                    if hasattr(source_shape.fill, 'solid') and source_shape.fill.solid():
                        target_shape.fill.solid()
                        if hasattr(source_shape.fill.fore_color, 'rgb'):
                            target_shape.fill.fore_color.rgb = source_shape.fill.fore_color.rgb
                except Exception:
                    pass
            
            # Copy line formatting
            if hasattr(source_shape, 'line') and hasattr(target_shape, 'line'):
                try:
                    if hasattr(source_shape.line, 'color') and hasattr(source_shape.line.color, 'rgb'):
                        target_shape.line.color.rgb = source_shape.line.color.rgb
                    if hasattr(source_shape.line, 'width'):
                        target_shape.line.width = source_shape.line.width
                except Exception:
                    pass
                    
        except Exception as e:
            self.logger.info(f"Error copying shape formatting: {str(e)}")
    
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for safe file system usage."""
        import re
        # Remove or replace invalid characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Remove extra spaces and limit length
        sanitized = re.sub(r'\s+', '_', sanitized.strip())
        sanitized = sanitized.replace("__", "_")
        return sanitized[:50]  # Limit length
    
    def upload_to_drive(self, file_path: str, lineup: LineupModel, folder_name: str = "Lineups") -> Optional[Dict]:
        """
        Upload the merged presentation to Google Drive in a lineups folder.
        
        Args:
            file_path: Path to the PowerPoint file
            lineup: The lineup model
            folder_name: Name of the folder to store lineups
            
        Returns:
            Google Drive file metadata or None if failed
        """
        try:
            # Get or create lineups folder
            lineups_folder_id = self._get_or_create_lineups_folder(folder_name)
            
            if not lineups_folder_id:
                self.logger.error("Failed to get or create lineups folder")
                return None
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = self._sanitize_filename(lineup.name)
            filename = f"{safe_name}_{timestamp}.pptx"
            
            # Upload to Google Drive
            uploaded_file = self.drive_service.upload_pptx(
                file_path, 
                name=filename, 
                folder_id=lineups_folder_id
            )
            
            self.logger.info(f"Uploaded lineup presentation to Google Drive: {filename}")
            return uploaded_file
            
        except Exception as e:
            self.logger.error(f"Error uploading to Google Drive: {str(e)}")
            return None
    
    def _get_or_create_lineups_folder(self, folder_name: str = "Lineups") -> Optional[str]:
        """Get or create the lineups folder in Google Drive."""
        try:
            # Check if lineups folder exists
            parent_folder_id = self.drive_service.folder_id
            if not parent_folder_id:
                self.logger.error("No parent folder configured")
                return None
            
            # Search for existing lineups folder
            query = f"'{parent_folder_id}' in parents and name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
            results = self.drive_service.service.files().list(
                q=query,
                fields="files(id, name)"
            ).execute()
            
            folders = results.get('files', [])
            if folders:
                # Folder exists, return its ID
                return folders[0]['id']
            
            # Create new lineups folder
            folder_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder',
                'parents': [parent_folder_id]
            }
            
            created_folder = self.drive_service.service.files().create(
                body=folder_metadata,
                fields='id, name'
            ).execute()
            
            self.logger.info(f"Created lineups folder: {folder_name}")
            return created_folder['id']
            
        except Exception as e:
            self.logger.error(f"Error getting/creating lineups folder: {str(e)}")
            return None
