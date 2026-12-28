# -*- coding: UTF-8 -*-

"""
Author: Edilberto Fonseca <edilberto.fonseca@outlook.com>
Copyright: (C) 2025 - 2026 Edilberto Fonseca

This file is covered by the GNU General Public License.
See the file COPYING for more details or visit:
https://www.gnu.org/licenses/gpl-2.0.html

-------------------------------------------------------------------------
AI DISCLOSURE / NOTA DE IA:
This project utilizes AI for code refactoring and logic suggestions.
All AI-generated code must be reviewed and tested by the author.
-------------------------------------------------------------------------

Created on: 07/02/2025
"""

import os
import re
import sys
from datetime import datetime

import addonHandler
import gui
import wx
from logHandler import log

from .varsConfig import ADDON_NAME, ADDON_PATH, getFormatCellPhone

# Get the configured phone format from the add-on configuration.
maskPhone = getFormatCellPhone()

# Initialize translation support before using _().
addonHandler.initTranslation()


# Add the lib/ folder to sys.path (only once).
LIB_FOLDER = "lib"
LIB_PATH = os.path.join(ADDON_PATH, LIB_FOLDER)

if os.path.isdir(LIB_PATH) and LIB_PATH not in sys.path:
	sys.path.insert(0, LIB_PATH)


try:
	from masked.textctrl import TextCtrl
except ImportError as e:
	log.error(
		f"[{ADDON_NAME}] Error when importing internal library 'MaskedTextCtrl': {e}",
	)
	raise ImportError(
		_("Mandatory Library Absent: MaskedTextCtrl"),
	) from e


class GeneralMessage(wx.Dialog):
	"""
	Dialog for creating and saving general messages.

	The dialog collects the sender's name, subject, message and phone
	number. Each saved message is stored in an individual text file.

	Attributes:
		_instance: Singleton instance of this class.
		_initialized (bool): Indicates whether the dialog was initialized.
	"""

	_instance = None

	def __new__(cls, *args, **kwargs):
		"""Create or return the singleton instance."""
		if cls._instance is None:
			instance = super().__new__(cls)
			instance._initialized = False
			instance._initializing = False
			cls._instance = instance

		return cls._instance

	def __init__(self, parent, title):
		"""Initialize the dialog and its controls."""
		if self._initialized or self._initializing:
			return

		self._initializing = True

		try:
			self.title = title

			super().__init__(
				parent,
				title=title,
				size=(800, 800),
				style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
			)

			self.Bind(
				wx.EVT_WINDOW_DESTROY,
				self._onInternalDestroy,
			)

			self._createInterface()

			self._initialized = True

		except Exception:
			# Allow a new instance to be created after initialization fails.
			if type(self)._instance is self:
				type(self)._instance = None

			raise

		finally:
			self._initializing = False

	def _createInterface(self):
		"""Create and arrange the dialog controls."""
		panel = wx.Panel(self)

		mainSizer = wx.BoxSizer(wx.VERTICAL)
		viewFieldsBox = wx.BoxSizer(wx.VERTICAL)
		viewButtonBox = wx.BoxSizer(wx.HORIZONTAL)

		# Sender name.
		self.labelName = wx.StaticText(
			panel,
			label=_("Sender: "),
		)

		self.textSenderName = wx.TextCtrl(
			panel,
			value="",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)

		self.textSenderName.Bind(
			wx.EVT_TEXT_ENTER,
			self.onFocusSenderName,
		)

		viewFieldsBox.Add(
			self.labelName,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)

		viewFieldsBox.Add(
			self.textSenderName,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Subject.
		self.labelSubject = wx.StaticText(
			panel,
			label=_("Subject: "),
		)

		self.textSubject = wx.TextCtrl(
			panel,
			value="",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)

		self.textSubject.Bind(
			wx.EVT_TEXT_ENTER,
			self.onFocusSubject,
		)

		viewFieldsBox.Add(
			self.labelSubject,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)

		viewFieldsBox.Add(
			self.textSubject,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Message text.
		self.labelMessage = wx.StaticText(
			panel,
			label=_("Message Text: "),
		)

		self.textMessage = wx.TextCtrl(
			panel,
			style=wx.TE_MULTILINE | wx.TE_PROCESS_ENTER,
			size=(300, 150),
		)

		self.textMessage.Bind(
			wx.EVT_TEXT_ENTER,
			self.onFocusMessage,
		)

		viewFieldsBox.Add(
			self.labelMessage,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)

		viewFieldsBox.Add(
			self.textMessage,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Sender's phone.
		self.labelPhone = wx.StaticText(
			panel,
			label=_("Sender's phone: "),
		)

		self.textPhone = TextCtrl(
			panel,
			mask=maskPhone,
			formatcodes="V",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)

		self.textPhone.Bind(
			wx.EVT_TEXT_ENTER,
			self.onFocusPhone,
		)

		self.textPhone.Bind(
			wx.EVT_CHAR_HOOK,
			self.onPasteAndClean,
		)

		viewFieldsBox.Add(
			self.labelPhone,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)

		viewFieldsBox.Add(
			self.textPhone,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Save button.
		self.saveButton = wx.Button(
			panel,
			label=_("Save & message"),
		)

		self.saveButton.Bind(
			wx.EVT_BUTTON,
			self.onSave,
		)

		viewButtonBox.Add(
			self.saveButton,
			flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM,
			border=10,
		)

		# Clean button.
		self.cleanButton = wx.Button(
			panel,
			label=_("C&lean"),
		)

		self.cleanButton.Bind(
			wx.EVT_BUTTON,
			self.onClean,
		)

		viewButtonBox.Add(
			self.cleanButton,
			flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM,
			border=10,
		)

		# Cancel button.
		self.cancelButton = wx.Button(
			panel,
			wx.ID_CANCEL,
			label=_("&Cancel"),
		)

		self.cancelButton.Bind(
			wx.EVT_BUTTON,
			self.onCancel,
		)

		viewButtonBox.Add(
			self.cancelButton,
			flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM,
			border=10,
		)

		mainSizer.Add(
			viewFieldsBox,
			flag=wx.EXPAND | wx.ALL,
			border=10,
		)

		mainSizer.Add(
			viewButtonBox,
			flag=wx.ALIGN_CENTER | wx.TOP,
			border=10,
		)

		panel.SetSizerAndFit(mainSizer)

	def onFocusSenderName(self, event):
		"""Move focus from the sender field to the subject field."""
		self.textSubject.SetFocus()

	def onFocusSubject(self, event):
		"""Move focus from the subject field to the message field."""
		self.textMessage.SetFocus()

	def onFocusMessage(self, event):
		"""Move focus from the message field to the phone field."""
		self.textPhone.SetFocus()

	def onFocusPhone(self, event):
		"""Save the message when Enter is pressed in the phone field."""
		self.onSave(event)

	def onSave(self, event=None):
		"""
		Validate, format and save the message.

		Each message is stored in a separate file.
		"""
		name = self.textSenderName.GetValue()
		subject = self.textSubject.GetValue()
		message = self.textMessage.GetValue()
		phone = self.textPhone.GetValue()

		if self._areRequiredFieldsEmpty(name, subject, message):
			return

		recado = self._formatMessage(
			name.strip(),
			message.strip(),
			phone,
		)

		fileName = self._generateFileName(subject)

		if self._saveMessageToFile(fileName, recado):
			self.showMessage(
				_("Saved message!"),
				_("Success"),
				wx.OK | wx.ICON_INFORMATION,
			)

			self.onClean()
			self.onCancel()

	def _areRequiredFieldsEmpty(self, name, subject, message):
		"""
		Check whether any required field is empty.

		Args:
			name (str): Sender's name.
			subject (str): Message subject.
			message (str): Message content.

		Returns:
			bool: True if at least one required field is empty.
		"""
		name = name.strip()
		subject = subject.strip()
		message = message.strip()

		if not name or not subject or not message:
			gui.messageBox(
				_(
					"The Name, Subject and Message Fields cannot be null!",
				),
				_("Attention"),
				wx.OK | wx.ICON_WARNING,
			)

			if not name:
				self.textSenderName.SetFocus()
			elif not subject:
				self.textSubject.SetFocus()
			else:
				self.textMessage.SetFocus()

			return True

		return False

	def _formatMessage(self, name, message, phone):
		"""
		Format the message with sender and timestamp information.

		Args:
			name (str): Sender's name.
			message (str): Message content.
			phone (str): Sender's phone number.

		Returns:
			str: Formatted message.
		"""
		timestamp = datetime.now().strftime("%H:%M %d/%m/%Y")

		# Check whether the phone field contains any digits.
		hasPhone = bool(re.search(r"\d", phone))

		if hasPhone:
			return f"{message}.\nContato: {phone}\n\nAvisado por {name} às {timestamp}\n"

		return f"{message}.\n\nAvisado por {name} às {timestamp}\n"

	def _generateFileName(self, subject):
		"""
		Generate a unique filename for an individual message.

		Invalid Windows filename characters are replaced with
		underscores.

		Args:
			subject (str): Message subject.

		Returns:
			str: Complete path of the message file.
		"""
		documentsPath = os.path.join(
			os.path.expanduser("~"),
			"Documents",
		)

		# Replace characters that are invalid in Windows filenames.
		safeSubject = re.sub(
			r'[\\/:*?"<>|]',
			"_",
			subject.strip(),
		)

		# Remove trailing spaces and dots, which are invalid in
		# Windows filenames.
		safeSubject = safeSubject.rstrip(" .")

		if not safeSubject:
			safeSubject = "recado"

		timestamp = datetime.now().strftime(
			"%H-%M-%S-%d-%m-%Y-%f",
		)

		fileName = f"{safeSubject} {timestamp}.txt"

		return os.path.join(
			documentsPath,
			fileName,
		)

	def _saveMessageToFile(self, fileName, recado):
		"""
		Save a message to an individual UTF-8 text file.

		The exclusive creation mode prevents an existing file from
		being overwritten or appended to.

		Args:
			fileName (str): Complete destination path.
			recado (str): Formatted message.

		Returns:
			bool: True if the file was saved successfully.
		"""
		try:
			os.makedirs(
				os.path.dirname(fileName),
				exist_ok=True,
			)

			with open(
				fileName,
				"x",
				encoding="utf-8",
				newline="\n",
			) as file:
				file.write(recado)

			return True

		except OSError as e:
			log.exception(
				f"[{ADDON_NAME}] Error when saving message.",
			)

			self.showMessage(
				_("Error when saving message: {}").format(str(e)),
				_("Error"),
				wx.OK | wx.ICON_ERROR,
			)

			return False

	def onClean(self, event=None):
		"""Clear all input fields and return focus to the sender field."""
		textControls = (
			self.textSenderName,
			self.textSubject,
			self.textMessage,
			self.textPhone,
		)

		for ctrl in textControls:
			ctrl.Clear()

		self.textSenderName.SetFocus()

	def showMessage(
		self,
		message,
		caption=None,
		style=None,
	):
		"""
		Display a message dialog.

		Args:
			message (str): Message to display.
			caption (str, optional): Dialog title.
			style (int, optional): wxPython dialog style.
		"""
		if caption is None:
			caption = _("Attention")

		if style is None:
			style = wx.OK | wx.ICON_INFORMATION

		gui.messageBox(
			message,
			caption,
			style,
		)

	def onCancel(self, event=None):
		"""Close the dialog."""
		if not self.IsBeingDeleted():
			self.Destroy()

	def onPasteAndClean(self, event):
		"""
		Paste only numeric characters from the clipboard.

		The clipboard is closed only when it was opened by this method.
		"""
		if event.GetKeyCode() == ord("V") and event.ControlDown():
			currentField = event.GetEventObject()
			openedHere = False

			try:
				if wx.TheClipboard.IsOpened():
					event.Skip()
					return

				if not wx.TheClipboard.Open():
					event.Skip()
					return

				openedHere = True

				data = wx.TextDataObject()
				success = wx.TheClipboard.GetData(data)

				if success:
					clipboardText = data.GetText()

					cleanText = re.sub(
						r"\D",
						"",
						clipboardText,
					)

					currentField.SetValue(cleanText)
					return

			except Exception:
				log.exception(
					f"[{ADDON_NAME}] Error when accessing clipboard.",
				)

			finally:
				if openedHere:
					wx.TheClipboard.Close()

		event.Skip()

	def _onInternalDestroy(self, event):
		"""Release the singleton reference when this dialog is destroyed."""
		if type(self)._instance is self:
			type(self)._instance = None

		event.Skip()
