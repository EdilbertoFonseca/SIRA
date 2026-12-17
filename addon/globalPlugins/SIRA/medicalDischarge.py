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

Created on: 19/03/2026Created on: 07/02/2025
"""

import os
import re
import sys
from datetime import datetime

import addonHandler
import gui
import wx
from logHandler import log

from .varsConfig import ADDON_NAME, ADDON_PATH, MASK_PHONE

# Add the lib/ folder to sys.path (only once)
LIB_FOLDER = "lib"
LIB_PATH = os.path.join(ADDON_PATH, LIB_FOLDER)

if os.path.isdir(LIB_PATH) and LIB_PATH not in sys.path:
	sys.path.insert(0, LIB_PATH)

try:
	from maskedTextCtrl import MaskedTextCtrl
except ImportError as e:
	log.error(f"[{ADDON_NAME}] Error when importing internal library 'MaskedTextCtrl': {e}")
	raise ImportError(_("Mandatory Library Absent: MaskedTextCtrl"))

# Initializes the translation
addonHandler.initTranslation()


class MedicalDischarge(wx.Dialog):
	"""
	Diálogo para o envio e armazenamento de altas médicas.

	Esta classe representa uma janela de diálogo no wxPython para coletar informações do remetente,
	incluindo nome, assunto, mensagem, data e hora da viagem, ponto de encontro e telefone.

	Atributos:
					_instance (AddonDialog): Instância única da classe (Singleton).
					title (str): Título da janela de diálogo.
					textSenderName (wx.TextCtrl): Campo de entrada para o nome do remetente.
					textSubject (wx.TextCtrl): Campo de entrada para o assunto.
					textMessage (wx.TextCtrl): Campo de entrada para o texto do recado.
					textDate (wx.TextCtrl): Campo de entrada para a data da viagem.
					textTime (wx.TextCtrl): Campo de entrada para o horário da viagem.
					textPoint (wx.TextCtrl): Campo de entrada para o ponto de encontro.
					textPhone (wx.TextCtrl): Campo de entrada para o telefone do remetente.
					save_button (wx.Button): Botão para salvar a mensagem.
					clean_button (wx.Button): Botão para limpar os campos.
					cancel_button (wx.Button): Botão para cancelar e fechar o diálogo.

	Métodos:
					__new__(cls, *args, **kwargs): Implementa o padrão Singleton, garantindo uma única instância da classe.
					__init__(self, parent, title): Inicializa a janela de diálogo e seus componentes gráficos.
					InitUI(self): Configura os elementos da interface do usuário, como rótulos, caixas de entrada e botões.
	"""

	_instance = None

	def __new__(cls, *args, **kwargs):
		# Make this a singleton.
		if MedicalDischarge._instance is None:
			return super(MedicalDischarge, cls).__new__(cls, *args, **kwargs)
		return MedicalDischarge._instance

	def __init__(self, parent, title):
		if MedicalDischarge._instance is not None:
			return
		MedicalDischarge._instance = self

		# translators: Title of medical discharge dialog.
		self.title = title

		# Window size definition
		WIDTH = 800
		HEIGHT = 800

		super(MedicalDischarge, self).__init__(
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
			self.textPatient,
			flag=wx.EXPAND | wx.LEFT | wx.RIGHT,
			border=5,
		)
		viewFieldsBox.Add(
			self.labelPatient,
			flag=wx.TOP | wx.LEFT,
			border=5,
		)

		# Endereço do paciente
		self.labelAddress = wx.StaticText(panel, label=_("Address: "))
		self.textAddress = wx.TextCtrl(
			panel,
			style=wx.TE_MULTILINE | wx.TE_PROCESS_ENTER,
			size=(300, 150),
		)
		self.textAddress.Bind(wx.EVT_TEXT_ENTER, self.onFocusAddress)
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
		self.textPatientContact = MaskedTextCtrl(
			panel,
			MASK_PHONE,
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
			value="Não informado",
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
		self.textEscortContact = MaskedTextCtrl(
			panel,
			MASK_PHONE,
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
		self.textContactPersonResponsibleForDischarge = MaskedTextCtrl(
			panel,
			MASK_PHONE,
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
		# Aplicando o sizer principal no painel
		panel.SetSizerAndFit(mainSizer)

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
		Salva a mensagem digitada em um arquivo de texto na pasta "Documentos" do usuário.

		Args:
						event (wx.Event): Evento disparado ao acionar a função de salvar.

		Comportamento:
						- Obtém os valores dos campos de entrada.
						- Formata a mensagem com informações adicionais, como data e horário da gravação.
						- Gera um nome de arquivo baseado no assunto e no timestamp atual.
						- Salva o conteúdo no arquivo dentro da pasta "Documentos".
						- Exibe uma mensagem de sucesso ou erro conforme o resultado da operação.
						- Após salvar, limpa os campos do formulário chamando `onClean`.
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
				_("High Medical Saves successfully!"),
				_(
					"Attention",
				),
				wx.OK | wx.ICON_INFORMATION,
			)
			self.onClean(event)
			self.onCancel(event)

	def _areRequiredFieldsEmpty(self, variables):
		emptyFields = [field for field, value in variables.items() if not value]
		if emptyFields:
			self.showMessage(_("Fill in all fields!"), _("Attention"), wx.OK | wx.ICON_WARNING)
			self.focusOnEmptyField(emptyFields[0])
			return True
		return False

	def focusOnEmptyField(self, field):
		if field == "hospital":
			self.textHospital.SetFocus()
		elif field == "paciente":
			self.textPatient.SetFocus()
		elif field == "observação":
			self.textAddress.SetFocus()
		elif field == "quarto":
			self.textHospitalRoom.SetFocus()
		elif field == "leito":
			self.textBed.SetFocus()
		elif field == "transporte":
			self.textTransporte.SetFocus()
		elif field == "contatoDoPaciente":
			self.textPatientContact.SetFocus()
		elif field == "acompanhante":
			self.textCompanion.SetFocus()
		elif field == "contatoDoAcompanhante":
			self.textEscortContact.SetFocus()
		elif field == "responsavelPelaAlta":
			self.textResponsibleForDischarge.SetFocus()
		elif field == "contatoDoResponsavelPelaAlta":
			self.textContactPersonResponsibleForDischarge.SetFocus()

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
		if variables["contatoDoPaciente"] != "(__) _____-____":
			msg += f"Contato: {variables['contatoDoPaciente']}\n"

		# Acompanhante
		if variables["acompanhante"].strip():
			msg += f"Acompanhante: {variables['acompanhante']}\n"

			# Contato do acompanhante
			if variables["contatoDoAcompanhante"] != "(__) _____-____":
				msg += f"Contato do acompanhante: {variables['contatoDoAcompanhante']}\n"

		msg += f"""
Avisado por {variables["responsavelPelaAlta"]} às {timestamp}.
Contato: {variables["contatoDoResponsavelPelaAlta"]}
"""

		return msg

	def _generateFileName(self, hospital):
		"""
		Gera o nome do arquivo baseado no assunto e no timestamp atual.

		Args:
						subject (str): Assunto da mensagem.

		Returns:
						str: Nome do arquivo a ser salvo.
		"""

		caminhoDocumentos = os.path.join(
			os.environ["USERPROFILE"],
			"Documents",
		)
		codFile = datetime.now().strftime("%H-%M %d-%m-%Y")
		return os.path.join(
			caminhoDocumentos,
			f"Alta médica - Hospital {hospital} {codFile}.txt" if hospital else "Alta médica.txt",
		)

	def _saveMessageToFile(self, fileName, altaMedica):
		"""
		Salva a mensagem no arquivo de texto.

		Args:
						file_name (str): Nome do arquivo onde a mensagem será salva.
						recado (str): A mensagem a ser salva no arquivo.

		Returns:
						bool: Retorna True se o salvamento for bem-sucedido, False caso contrário.
		"""
		try:
			with open(fileName, "a") as file:
				file.write(altaMedica + "\n")
			return True
		except Exception as e:
			self.showMessage(
				_(
					"Error when saving message: {}".format(
						str(e),
					),
				),
				_("Error"),
				wx.OK | wx.ICON_ERROR,
			)
			return False

	def onClean(self, event):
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

	def onCancel(self, event):
		"""
		Manipula o evento de cancelamento da janela.

		Args:
						event (wx.Event): Evento disparado quando o usuário cancela a ação.

		Comportamento:
						Fecha a janela atual ao ser chamado.
		"""
		self.Destroy()

	def onPasteAndClean(self, event):
		# Check if it is Ctrl+V
		if event.GetKeyCode() == ord("V") and event.ControlDown():
			# Get the currently focused field (the one that triggered the event)
			currentField = event.GetEventObject()

			# Open the Windows clipboard
			if not wx.TheClipboard.IsOpened():
				wx.TheClipboard.Open()
				data = wx.TextDataObject()
				success = wx.TheClipboard.GetData(data)
				wx.TheClipboard.Close()

				if success:
					clipboardText = data.GetText()
					# Remove all non-digit characters from the clipboard text
					cleanText = re.sub(r"\D", "", clipboardText)

					# Inserts only clean numbers in the focused field
					currentField.SetValue(cleanText)
					return  # Block the original "dirty" Ctrl+V

		# If it's not Ctrl+V, let other keys (arrows, numbers, backspace) pass
		event.Skip()

	def _onInternalDestroy(self, evt):
		# Clears the Singleton instance so that the next __new__ creates a new one
		MedicalDischarge._instance = None
		evt.Skip()
