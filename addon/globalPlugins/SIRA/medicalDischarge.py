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
Last modified: 27/12/2026
"""

from __future__ import annotations

import os
import re
import sys
from datetime import datetime
from typing import ClassVar

import addonHandler
import gui
import wx
from logHandler import log

from .varsConfig import ADDON_NAME, ADDON_PATH, getFormatCellPhone

# Get the configured phone format from the add-on configuration.
maskPhone = getFormatCellPhone()

# Initializes the translation before using _().
addonHandler.initTranslation()

# Add the lib/ folder to sys.path (only once)
LIB_FOLDER = "lib"
LIB_PATH = os.path.join(ADDON_PATH, LIB_FOLDER)

if os.path.isdir(LIB_PATH) and LIB_PATH not in sys.path:
	sys.path.insert(0, LIB_PATH)

try:
	from masked.textctrl import TextCtrl
except ImportError as e:
	log.exception(f"[{ADDON_NAME}] Error importing the internal library 'MaskedTextCtrl'")
	raise ImportError(_("Mandatory library absent: MaskedTextCtrl")) from e


class MedicalDischarge(wx.Dialog):
	"""Dialog for recording and saving medical discharge information."""

	_instance: ClassVar[MedicalDischarge | None] = None

	def __new__(cls, *args, **kwargs):
		if cls._instance is None:
			return super().__new__(cls)
		return cls._instance

	def __init__(self, parent, title):
		if type(self)._instance is self or getattr(self, "_initialized", False):
			return

		# translators: Title of medical discharge dialog.
		self.title = title

		WIDTH = 800
		HEIGHT = 800

		super().__init__(
			parent,
			title=title,
			size=(WIDTH, HEIGHT),
			style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
		)
		self.Bind(wx.EVT_WINDOW_DESTROY, self._onInternalDestroy)

		# Layout
		panel = wx.Panel(self)
		mainSizer = wx.BoxSizer(wx.VERTICAL)
		viewFieldsBox = wx.BoxSizer(wx.VERTICAL)
		viewButtonBox = wx.BoxSizer(wx.HORIZONTAL)

		# Nome do Hospital
		self.labelHospital = wx.StaticText(panel, label=_("Hospital: "))
		self.textHospital = wx.TextCtrl(panel, value="", size=(300, -1), style=wx.TE_PROCESS_ENTER)
		self.textHospital.Bind(wx.EVT_TEXT_ENTER, self.onFocusHospital)
		viewFieldsBox.Add(
			self.labelHospital,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)
		viewFieldsBox.Add(
			self.textHospital,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Paciente
		self.labelPatient = wx.StaticText(panel, label=_("Patient: "))
		self.textPatient = wx.TextCtrl(panel, value="", size=(300, -1), style=wx.TE_PROCESS_ENTER)
		self.textPatient.Bind(wx.EVT_TEXT_ENTER, self.onFocusPatient)
		viewFieldsBox.Add(
			self.labelPatient,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)
		viewFieldsBox.Add(
			self.textPatient,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Endereço do paciente
		self.labelAddress = wx.StaticText(panel, label=_("Address: "))
		self.textAddress = wx.TextCtrl(
			panel,
			style=wx.TE_MULTILINE,
			size=(300, 150),
		)
		viewFieldsBox.Add(
			self.labelAddress,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)
		viewFieldsBox.Add(
			self.textAddress,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Quarto
		self.labelHospitalRoom = wx.StaticText(panel, label=_("Hospital room: "))
		self.textHospitalRoom = wx.TextCtrl(panel, value="", size=(300, -1), style=wx.TE_PROCESS_ENTER)
		self.textHospitalRoom.Bind(wx.EVT_TEXT_ENTER, self.onFocusHospitalRoom)
		viewFieldsBox.Add(self.labelHospitalRoom, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textHospitalRoom,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Leito
		self.labelBed = wx.StaticText(panel, label=_("Bed: "))
		self.textBed = wx.TextCtrl(panel, value="", size=(300, -1), style=wx.TE_PROCESS_ENTER)
		self.textBed.Bind(wx.EVT_TEXT_ENTER, self.onFocusBed)
		viewFieldsBox.Add(self.labelBed, flag=wx.TOP | wx.LEFT, border=5)
		viewFieldsBox.Add(
			self.textBed,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Transporte
		self.labelTransporte = wx.StaticText(panel, label=_("Transporte: "))
		self.textTransporte = wx.TextCtrl(panel, size=(250, 25), style=wx.TE_PROCESS_ENTER)
		self.textTransporte.Bind(wx.EVT_TEXT_ENTER, self.onFocusTransporte)
		viewFieldsBox.Add(
			self.labelTransporte,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)
		viewFieldsBox.Add(
			self.textTransporte,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Telefone do paciente
		self.labelPatientContact = wx.StaticText(
			panel,
			label=_("Patient contact: "),
		)
		self.textPatientContact = TextCtrl(
			panel,
			mask=maskPhone,
			formatcodes="V",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textPatientContact.Bind(wx.EVT_CHAR_HOOK, self.onPasteAndClean)
		self.textPatientContact.Bind(wx.EVT_TEXT_ENTER, self.onFocusPatientContact)
		viewFieldsBox.Add(
			self.labelPatientContact,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)
		viewFieldsBox.Add(
			self.textPatientContact,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Acompanhante
		self.labelCompanion = wx.StaticText(
			panel,
			label=_("Escort: "),
		)
		self.textCompanion = wx.TextCtrl(
			panel,
			value="",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textCompanion.Bind(wx.EVT_TEXT_ENTER, self.onFocusCompanion)
		viewFieldsBox.Add(
			self.labelCompanion,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)
		viewFieldsBox.Add(
			self.textCompanion,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Telefone do Acompanhante
		self.labelEscortContact = wx.StaticText(
			panel,
			label=_("Escort contact: "),
		)
		self.textEscortContact = TextCtrl(
			panel,
			mask=maskPhone,
			formatcodes="V",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textEscortContact.Bind(wx.EVT_TEXT_ENTER, self.onFocusEscortContact)
		self.textEscortContact.Bind(wx.EVT_CHAR_HOOK, self.onPasteAndClean)
		viewFieldsBox.Add(
			self.labelEscortContact,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)
		viewFieldsBox.Add(
			self.textEscortContact,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Responsável pela alta
		self.labelResponsibleForDischarge = wx.StaticText(
			panel,
			label=_("Responsible for discharge: "),
		)
		self.textResponsibleForDischarge = wx.TextCtrl(
			panel,
			value="",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textResponsibleForDischarge.Bind(wx.EVT_TEXT_ENTER, self.onFocusResponsibleForDischarge)
		viewFieldsBox.Add(
			self.labelResponsibleForDischarge,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)
		viewFieldsBox.Add(
			self.textResponsibleForDischarge,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Telefone do Responsável pela alta
		self.labelContactPersonResponsibleForDischarge = wx.StaticText(
			panel,
			label=_("Contact Person Responsible for Discharge: "),
		)
		self.textContactPersonResponsibleForDischarge = TextCtrl(
			panel,
			mask=maskPhone,
			formatcodes="V",
			size=(300, -1),
			style=wx.TE_PROCESS_ENTER,
		)
		self.textContactPersonResponsibleForDischarge.Bind(
			wx.EVT_TEXT_ENTER,
			self.onFocusContactPersonResponsibleForDischarge,
		)
		self.textContactPersonResponsibleForDischarge.Bind(wx.EVT_CHAR_HOOK, self.onPasteAndClean)
		viewFieldsBox.Add(
			self.labelContactPersonResponsibleForDischarge,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)
		viewFieldsBox.Add(
			self.textContactPersonResponsibleForDischarge,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)

		# Botão para Salvar o recado
		self.saveButton = wx.Button(panel, label=_("&Save"))
		self.saveButton.Bind(wx.EVT_BUTTON, self.onSave)
		viewButtonBox.Add(
			self.saveButton,
			flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM,
			border=10,
		)

		# Botão para limpar os campos
		self.cleanButton = wx.Button(panel, label=_("C&lean"))
		self.cleanButton.Bind(wx.EVT_BUTTON, self.onClean)
		viewButtonBox.Add(
			self.cleanButton,
			flag=wx.ALIGN_CENTER | wx.TOP | wx.BOTTOM,
			border=10,
		)

		# Botão para cancelar o diálogo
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
		# Apply the panel and dialog sizers separately so resizing works correctly.
		panel.SetSizer(mainSizer)
		dialogSizer = wx.BoxSizer(wx.VERTICAL)
		dialogSizer.Add(panel, 1, wx.EXPAND)
		self.SetSizer(dialogSizer)
		self.SetSize((WIDTH, HEIGHT))
		self.Centre()

		# Register the instance only after successful dialog initialization.
		type(self)._instance = self
		self._initialized = True

	def onFocusHospital(self, event):
		self.textPatient.SetFocus()

	def onFocusPatient(self, event):
		self.textAddress.SetFocus()

	def onFocusAddress(self, event):
		self.textHospitalRoom.SetFocus()

	def onFocusHospitalRoom(self, event):
		self.textBed.SetFocus()

	def onFocusBed(self, event):
		self.textTransporte.SetFocus()

	def onFocusTransporte(self, event):
		self.textPatientContact.SetFocus()

	def onFocusPatientContact(self, event):
		self.textCompanion.SetFocus()

	def onFocusCompanion(self, event):
		self.textEscortContact.SetFocus()

	def onFocusEscortContact(self, event):
		self.textResponsibleForDischarge.SetFocus()

	def onFocusResponsibleForDischarge(self, event):
		self.textContactPersonResponsibleForDischarge.SetFocus()

	def onFocusContactPersonResponsibleForDischarge(self, event):
		self.onSave(event)

	def onSave(self, event):
		"""
		Salva os dados da alta médica em um arquivo de texto na pasta Documentos.

		The form is closed after a successful save. Validation or file errors
		leave the dialog open so the user can correct the information.
		"""

		# Obtendo os valores dos campos
		variables = {
			"hospital": self.textHospital.GetValue(),
			"paciente": self.textPatient.GetValue(),
			"endereço": self.textAddress.GetValue(),
			"quarto": self.textHospitalRoom.GetValue(),
			"leito": self.textBed.GetValue(),
			"transporte": self.textTransporte.GetValue(),
			"contatoDoPaciente": self.textPatientContact.GetValue(),
			"acompanhante": self.textCompanion.GetValue(),
			"contatoDoAcompanhante": self.textEscortContact.GetValue(),
			"responsavelPelaAlta": self.textResponsibleForDischarge.GetValue(),
			"contatoDoResponsavelPelaAlta": self.textContactPersonResponsibleForDischarge.GetValue(),
		}

		# Verifica se os campos obrigatórios estão vazios
		if self._areRequiredFieldsEmpty(variables):
			return

		# Formata a mensagem
		altaMedica = self._formatMessage(variables)

		# Gera o caminho e nome do arquivo
		fileName = self._generateFileName(variables["hospital"])

		# Tenta salvar o arquivo
		if self._saveMessageToFile(fileName, altaMedica):
			self.showMessage(
				_("Medical discharge saved successfully!"),
				_("Attention"),
				wx.OK | wx.ICON_INFORMATION,
			)
			self.onCancel(event)

	def _areRequiredFieldsEmpty(self, variables):
		"""Validate the fields required to record a medical discharge."""
		requiredFields = (
			"hospital",
			"paciente",
			"endereço",
			"quarto",
			"leito",
			"transporte",
			"responsavelPelaAlta",
		)
		emptyFields = [field for field in requiredFields if not variables.get(field, "").strip()]
		if emptyFields:
			self.showMessage(
				_("Please fill in all required fields."),
				_("Attention"),
				wx.OK | wx.ICON_WARNING,
			)
			self.focusOnEmptyField(emptyFields[0])
			return True
		return False

	def focusOnEmptyField(self, field):
		"""Move the focus to the first required field that needs attention."""
		fieldControls = {
			"hospital": self.textHospital,
			"paciente": self.textPatient,
			"endereço": self.textAddress,
			"quarto": self.textHospitalRoom,
			"leito": self.textBed,
			"transporte": self.textTransporte,
			"responsavelPelaAlta": self.textResponsibleForDischarge,
		}
		ctrl = fieldControls.get(field)
		if ctrl is not None:
			ctrl.SetFocus()

	def _formatMessage(self, variables):
		"""
		Formata a mensagem com os dados coletados.

		Returns:
			str: A mensagem formatada.
		"""

		timestamp = datetime.now().strftime("%H:%M %d/%m/%Y")

		msg = f"""ALTA MÉDICA

Hospital {variables["hospital"]}
Paciente: {variables["paciente"]}
Endereço: {variables["endereço"]}
Quarto: {variables["quarto"]}
Leito: {variables["leito"]}
Transporte: {variables["transporte"]}
"""

		# Contato do paciente
		if self._hasPhoneNumber(variables["contatoDoPaciente"]):
			msg += f"Contato: {variables['contatoDoPaciente']}\n"

		# Acompanhante
		if variables["acompanhante"].strip():
			msg += f"Acompanhante: {variables['acompanhante']}\n"

			# Contato do acompanhante
			if self._hasPhoneNumber(variables["contatoDoAcompanhante"]):
				msg += f"Contato do acompanhante: {variables['contatoDoAcompanhante']}\n"

		msg += f"\nAvisado por {variables['responsavelPelaAlta']} às {timestamp}.\n"
		if self._hasPhoneNumber(variables["contatoDoResponsavelPelaAlta"]):
			msg += f"Contato: {variables['contatoDoResponsavelPelaAlta']}\n"

		return msg

	def _hasPhoneNumber(self, value):
		"""Return whether a masked phone value contains at least one digit."""
		return bool(re.search(r"\d", value or ""))

	def _generateFileName(self, hospital):
		"""Generate a safe, timestamped file path in the Documents folder."""
		documentsPath = wx.StandardPaths.Get().GetDocumentsDir()
		if not documentsPath:
			documentsPath = os.path.join(os.path.expanduser("~"), "Documents")

		# Remove characters that are not allowed in Windows file names.
		safeHospital = re.sub(r'[\\/:*?"<>|]', "_", hospital).strip().rstrip(".")
		timestamp = datetime.now().strftime("%H-%M-%S %d-%m-%Y-%f")
		fileName = (
			f"Alta médica - Hospital {safeHospital} {timestamp}.txt"
			if safeHospital
			else f"Alta médica {timestamp}.txt"
		)
		return os.path.join(documentsPath, fileName)

	def _saveMessageToFile(self, fileName, altaMedica):
		"""Append the formatted medical discharge to a UTF-8 text file."""
		try:
			with open(fileName, "a", encoding="utf-8") as file:
				file.write(altaMedica.rstrip() + "\n\n")
			return True
		except OSError as e:
			log.exception(f"[{ADDON_NAME}] Error saving medical discharge to {fileName}")
			self.showMessage(
				_("Error when saving the medical discharge: {error}").format(error=str(e)),
				_("Error"),
				wx.OK | wx.ICON_ERROR,
			)
			return False

	def onClean(self, event=None):
		"""
		Limpa os campos de entrada do formulário.

		Args:
						event (wx.Event): Evento disparado ao acionar a limpeza dos campos.

		Comportamento:
						- Remove o conteúdo de todos os campos de texto listados.
						- Move o foco para o campo do remetente após a limpeza.
		"""
		textControls = [
			self.textHospital,
			self.textPatient,
			self.textBed,
			self.textHospitalRoom,
			self.textTransporte,
			self.textPatientContact,
			self.textCompanion,
			self.textEscortContact,
			self.textAddress,
			self.textResponsibleForDischarge,
			self.textContactPersonResponsibleForDischarge,
		]

		# Percorre os campos efetuando a limpeza
		for ctrl in textControls:
			ctrl.Clear()

		# Foca no campo hospital
		self.textHospital.SetFocus()

	def showMessage(self, message, caption=None, style=None):
		"""
		Displays a message to the user in a dialog box.

		Args:
			message (str): The message to be displayed.
			caption (str, optional): The title of the dialog box. The default is ("").
			style (int, optional): The style of the dialog box,
			combining flags like wx.OK,
			wx.CANCEL, wx.ICON_INFORMATION, etc. The default is wx.OK | wx.ICON_INFORMATION.
		"""

		# Avoid function calls or complex expressions in default parameter values.
		if caption is None:
			caption = _("Attention")
		if style is None:
			style = wx.OK | wx.ICON_INFORMATION

		gui.messageBox(message, caption, style)

	def onCancel(self, event=None):
		"""
		Manipula o evento de cancelamento da janela.

		Args:
						event (wx.Event): Evento disparado quando o usuário cancela a ação.

		Comportamento:
						Fecha a janela atual ao ser chamado.
		"""
		self.Destroy()

	def onPasteAndClean(self, event):
		"""Paste digits only into a masked phone control."""
		if event.GetKeyCode() in (ord("V"), ord("v")) and event.ControlDown():
			currentField = event.GetEventObject()
			clipboard = wx.TheClipboard

			# Do not interfere with a clipboard session opened by another component.
			if clipboard.IsOpened():
				event.Skip()
				return

			if not clipboard.Open():
				event.Skip()
				return

			try:
				data = wx.TextDataObject()
				success = clipboard.GetData(data)
				clipboardText = data.GetText() if success else ""
			finally:
				clipboard.Close()

			if success:
				cleanText = re.sub(r"\D", "", clipboardText)
				if cleanText:
					currentField.SetValue(cleanText)
				# Block the default paste even when the clipboard has no digits.
				return

		event.Skip()

	def _onInternalDestroy(self, event):
		"""Release the Singleton reference when this dialog is destroyed."""
		if type(self)._instance is self:
			type(self)._instance = None
			self._initialized = False
		event.Skip()
