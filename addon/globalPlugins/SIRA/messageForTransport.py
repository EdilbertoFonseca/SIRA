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
All AI-generated code was manually reviewed and tested by the author.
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

from .varsConfig import ADDON_NAME, ADDON_PATH, MASK_DATE, MASK_TIME, getFormatCellPhone

# Get the configured phone format from the add-on configuration.
maskPhone = getFormatCellPhone()

# Initializes translations before using the translation function.
addonHandler.initTranslation()


# Add the lib/ folder to sys.path (only once).
LIB_FOLDER = "lib"
LIB_PATH = os.path.join(ADDON_PATH, LIB_FOLDER)

if os.path.isdir(LIB_PATH) and LIB_PATH not in sys.path:
	sys.path.insert(0, LIB_PATH)

try:
	from masked.textctrl import TextCtrl
except ImportError as error:
	log.error(
		f"[{ADDON_NAME}] Error when importing internal library 'MaskedTextCtrl': {error}",
	)
	raise ImportError(_("Mandatory Library Absent: MaskedTextCtrl")) from error


class MessageForTransport(wx.Dialog):
	"""
	Dialog for entering and saving patient transport cancellation messages.

	The dialog is a singleton: only one active instance can exist at a time.
	"""

	_instance = None

	def __new__(cls, *args, **kwargs):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance._initialized = False
		return cls._instance

	def __init__(self, parent, title):
		if self._initialized:
			return

		# Initialize the native wx.Dialog before building its controls.
		super().__init__(
			parent,
			title=title,
			size=(800, 800),
			style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
		)

		self.title = title
		self.Bind(wx.EVT_WINDOW_DESTROY, self._onInternalDestroy)

		panel = wx.Panel(self)
		mainSizer = wx.BoxSizer(wx.VERTICAL)
		viewFieldsBox = wx.BoxSizer(wx.VERTICAL)
		viewButtonBox = wx.BoxSizer(wx.HORIZONTAL)

		# Sender name.
		self.labelName = wx.StaticText(panel, label=_("Sender: "))
		self.textSenderName = wx.TextCtrl(
			panel,
			value="",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textSenderName.Bind(wx.EVT_TEXT_ENTER, self.onFocusSenderName)
		viewFieldsBox.Add(self.labelName, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textSenderName,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Subject.
		self.labelSubject = wx.StaticText(panel, label=_("Subject: "))
		self.textSubject = wx.TextCtrl(
			panel,
			value="Recado para o transporte",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textSubject.Bind(wx.EVT_TEXT_ENTER, self.onFocusSubject)
		viewFieldsBox.Add(self.labelSubject, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textSubject,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Patient name.
		self.labelPatient = wx.StaticText(panel, label=_("Patient: "))
		self.textPatient = wx.TextCtrl(
			panel,
			style=wx.TE_MULTILINE | wx.TE_PROCESS_ENTER,
			size=(300, 150),
		)
		self.textPatient.Bind(wx.EVT_TEXT_ENTER, self.onFocusPatient)
		viewFieldsBox.Add(self.labelPatient, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textPatient,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Travel date.
		self.labelDate = wx.StaticText(panel, label=_("Travel date: "))
		self.textDate = TextCtrl(
			panel,
			mask=MASK_DATE,
			size=(250, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textDate.Bind(wx.EVT_TEXT_ENTER, self.onFocusDate)
		viewFieldsBox.Add(self.labelDate, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textDate,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Travel time.
		self.labelTime = wx.StaticText(panel, label=_("Time of Travel: "))
		self.textTime = TextCtrl(
			panel,
			mask=MASK_TIME,
			size=(250, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textTime.Bind(wx.EVT_TEXT_ENTER, self.onFocusTime)
		viewFieldsBox.Add(self.labelTime, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textTime,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Destination city.
		self.labelCity = wx.StaticText(panel, label=_("City: "))
		self.textCity = wx.TextCtrl(
			panel,
			-1,
			size=(250, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textCity.Bind(wx.EVT_TEXT_ENTER, self.onFocusCity)
		viewFieldsBox.Add(self.labelCity, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textCity,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Meeting point.
		self.labelPoint = wx.StaticText(panel, label=_("Point: "))
		self.textPoint = wx.TextCtrl(
			panel,
			size=(250, 25),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textPoint.Bind(wx.EVT_TEXT_ENTER, self.onFocusPoint)
		viewFieldsBox.Add(self.labelPoint, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textPoint,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Sender phone number.
		self.labelPhone = wx.StaticText(panel, label=_("Sender's phone: "))
		self.textPhone = TextCtrl(
			panel,
			mask=maskPhone,
			formatcodes="V",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textPhone.Bind(wx.EVT_TEXT_ENTER, self.onFocusPhone)
		self.textPhone.Bind(wx.EVT_CHAR_HOOK, self.onPasteAndClean)
		viewFieldsBox.Add(self.labelPhone, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textPhone,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Save button.
		self.saveButton = wx.Button(panel, label=_("Save & message"))
		self.saveButton.Bind(wx.EVT_BUTTON, self.onSave)
		viewButtonBox.Add(
			self.saveButton,
			flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM,
			border=10,
		)

		# Clear button.
		self.cleanButton = wx.Button(panel, label=_("C&lean"))
		self.cleanButton.Bind(wx.EVT_BUTTON, self.onClean)
		viewButtonBox.Add(
			self.cleanButton,
			flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM,
			border=10,
		)

		# Cancel button.
		self.cancelButton = wx.Button(panel, wx.ID_CANCEL, label=_("&Cancel"))
		self.cancelButton.Bind(wx.EVT_BUTTON, self.onCancel)
		viewButtonBox.Add(
			self.cancelButton,
			flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM,
			border=10,
		)

		mainSizer.Add(viewFieldsBox, flag=wx.EXPAND | wx.ALL, border=10)
		mainSizer.Add(
			viewButtonBox,
			flag=wx.ALIGN_CENTER | wx.TOP,
			border=10,
		)
		panel.SetSizerAndFit(mainSizer)

		# Mark the instance as initialized only after successful construction.
		self._initialized = True

	def onFocusSenderName(self, event):
		self.textSubject.SetFocus()

	def onFocusSubject(self, event):
		self.textPatient.SetFocus()

	def onFocusPatient(self, event):
		self.textDate.SetFocus()

	def onFocusDate(self, event):
		self.textTime.SetFocus()

	def onFocusTime(self, event):
		self.textCity.SetFocus()

	def onFocusCity(self, event):
		self.textPoint.SetFocus()

	def onFocusPoint(self, event):
		self.textPhone.SetFocus()

	def onFocusPhone(self, event):
		# Pressing Enter in the phone field saves the message.
		self.onSave(event)

	def onSave(self, event=None):
		"""
		Validate the form and save one message in an individual text file.

		Args:
			event (wx.Event, optional): Event that triggered the save operation.
		"""
		name = self.textSenderName.GetValue().strip()
		subject = self.textSubject.GetValue().strip()
		patient = self.textPatient.GetValue().strip()
		date = self.textDate.GetValue().strip()
		time = self.textTime.GetValue().strip()
		city = self.textCity.GetValue().strip()
		point = self.textPoint.GetValue().strip()
		phone = self.textPhone.GetValue().strip()

		if self._areRequiredFieldsEmpty(
			name,
			subject,
			patient,
			date,
			time,
			city,
		):
			return

		recado = self._formatMessage(
			name,
			patient,
			date,
			time,
			city,
			point,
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

	def _areRequiredFieldsEmpty(
		self,
		name,
		subject,
		patient,
		date,
		time,
		city,
	):
		"""
		Check required fields and verify that date and time masks are complete.

		Returns:
			bool: True when at least one required field is invalid.
		"""
		requiredFields = (
			(name, self.textSenderName),
			(subject, self.textSubject),
			(patient, self.textPatient),
			(date, self.textDate),
			(time, self.textTime),
			(city, self.textCity),
		)

		for value, control in requiredFields:
			if not value:
				gui.messageBox(
					_(
						"""The Sender, Subject, Patient, Travel date, Travel time and City fields are required.""",
					),
					_("Attention"),
					wx.OK | wx.ICON_WARNING,
				)
				control.SetFocus()
				return True

		# Masked controls may contain mask characters even when incomplete.
		if not self._isMaskComplete(date, MASK_DATE):
			gui.messageBox(
				_("Enter a complete travel date."),
				_("Attention"),
				wx.OK | wx.ICON_WARNING,
			)
			self.textDate.SetFocus()
			return True

		if not self._isMaskComplete(time, MASK_TIME):
			gui.messageBox(
				_("Enter a complete travel time."),
				_("Attention"),
				wx.OK | wx.ICON_WARNING,
			)
			self.textTime.SetFocus()
			return True

		return False

	def _isMaskComplete(self, value, mask):
		"""
		Check whether all numeric positions in a mask are filled.

		Args:
			value (str): Current control value.
			mask (str): Input mask.

		Returns:
			bool: True if all required numeric positions are filled.
		"""
		expectedDigits = sum(char in "Xx#9" for char in mask)

		enteredDigits = sum(char.isdigit() for char in value)

		return expectedDigits > 0 and enteredDigits == expectedDigits

	def _formatMessage(self, name, patient, date, time, city, point, phone):
		"""
		Format the cancellation message using the submitted form values.

		Args:
			name (str): Sender's name.
			patient (str): Patient's name.
			date (str): Travel date.
			time (str): Travel time.
			city (str): Destination city.
			point (str): Meeting point.
			phone (str): Sender's phone number.

		Returns:
			str: Formatted message.
		"""
		timestamp = datetime.now().strftime("%H:%M %d/%m/%Y")
		message = (
			f"{name} solicitou o cancelamento da viagem agendada para "
			f"{patient} marcada para o dia {date} às {time}, "
			f"com destino à cidade de {city}.\n"
		)

		if point:
			message += f"Ponto: {point}\n"

		if phone and re.sub(r"\D", "", phone):
			message += f"Contato: {phone}\n"

		message += f"\nAvisado por {name} às {timestamp}\n"
		return message

	def _generateFileName(self, subject):
		"""
		Generate a unique file path in the user's Documents folder.

		Each saved message receives its own file. Characters not allowed in
		Windows file names are replaced with underscores.
		"""
		documentsPath = os.path.join(
			os.path.expanduser("~"),
			"Documents",
		)
		os.makedirs(documentsPath, exist_ok=True)

		safeSubject = re.sub(r'[\\/:*?"<>|]', "_", subject).strip(" .")
		if not safeSubject:
			safeSubject = "recado"

		timestamp = datetime.now().strftime("%H-%M-%S %d-%m-%Y-%f")
		return os.path.join(
			documentsPath,
			f"{safeSubject} {timestamp}.txt",
		)

	def _saveMessageToFile(self, fileName, recado):
		"""
		Write the message to its own UTF-8 text file.

		Returns:
			bool: True when the file was saved successfully.
		"""
		try:
			with open(fileName, "x", encoding="utf-8", newline="\n") as file:
				file.write(recado)
			return True
		except OSError as error:
			log.exception(
				f"[{ADDON_NAME}] Error when saving transport message.",
			)
			self.showMessage(
				_("Error when saving message: {}").format(str(error)),
				_("Error"),
				wx.OK | wx.ICON_ERROR,
			)
			return False

	def onClean(self, event=None):
		"""Clear the form and restore its default subject."""
		textControls = (
			self.textSenderName,
			self.textSubject,
			self.textPatient,
			self.textTime,
			self.textDate,
			self.textCity,
			self.textPoint,
			self.textPhone,
		)

		for control in textControls:
			control.Clear()

		self.textSubject.SetValue("Recado para o transporte")
		self.textSenderName.SetFocus()

	def showMessage(self, message, caption=None, style=None):
		"""Display a message box with the supplied caption and style."""
		if caption is None:
			caption = _("Attention")
		if style is None:
			style = wx.OK | wx.ICON_INFORMATION

		gui.messageBox(message, caption, style)

	def onCancel(self, event=None):
		"""Close the dialog."""
		if not self.IsBeingDeleted():
			self.Destroy()

	def onPasteAndClean(self, event):
		"""
		Paste only digits into the phone field when Ctrl+V is pressed.

		Other keyboard input is passed to the native control.
		"""
		if event.GetKeyCode() == ord("V") and event.ControlDown():
			currentField = event.GetEventObject()
			clipboard = wx.TheClipboard
			openedHere = False

			try:
				if not clipboard.IsOpened():
					openedHere = clipboard.Open()

				if openedHere:
					data = wx.TextDataObject()
					if clipboard.GetData(data):
						cleanText = re.sub(r"\D", "", data.GetText())
						if cleanText:
							currentField.SetValue(cleanText)
						return
			finally:
				if openedHere and clipboard.IsOpened():
					clipboard.Close()

		event.Skip()

	def _onInternalDestroy(self, event):
		"""Release the singleton reference when this dialog is destroyed."""
		if MessageForTransport._instance is self:
			MessageForTransport._instance = None
		event.Skip()
