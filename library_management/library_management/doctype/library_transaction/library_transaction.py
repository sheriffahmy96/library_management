# Copyright (c) 2025, Sherif Fahmy and contributors
# For license information, please see license.txt
import frappe
from frappe.model import docstatus
from frappe.model.document import Document
from frappe.model.docstatus import DocStatus

class LibraryTransaction(Document):
	def before_submit(self):
		if self.type == "Issue":
			self.validate_issue()
			# retrieve an existing "Article" document from database using its name (self.article)
			article = frappe.get_doc("Article", self.article)
			article.status = "Issued" # #set article status to be issued
			# article variable is assigned to the entire fields and values of the retrieved article
			# from the article doctype
			article.save()

		elif self.type == "Return":
			self.validate_return()
			article = frappe.get_doc("Article", self.article)
			article.status = "Available" #set article status to be Available
			article.save()

	def validate_issue(self):
		self.validate_membership()
		article = frappe.get_doc("Article", self.article)
		if article.status == "Issued": # article cannot be issued if it is already issued
			frappe.throw("Article is already issued by another member.")

	def validate_return(self):
		article = frappe.get_doc("Article", self.article)
		if article.status == "Available":  # article cannot be returned if it is not issued first
			frappe.throw("Article cannot be returned without being issued first.")

	def validate_maximum_limit(self):
		max_articles = frappe.db.get_single_value("Library Settings", "max_articles")
		count = frappe.db.count(
			"Library Transaction",
			{
				"library_member": self.library_member,
				"type": "Issue",
				"docstatus": DocStatus.submitted(),
			},
		)
		if count >= max_articles :
			frappe.throw("Maximum limit reached for issuing articles.")

	def validate_membership(self):
		valid_membership = frappe.db.exists( #check if a valid membership exists for library member
			"Library Membership",
			{
					"library_member": self.library_member,
					"docstatus": DocStatus.submitted(),
					"from_date": ("<", self.date), #check if from_date < transaction date
					"to_date": (">", self.date), #check if to_date > transaction date
			},
		)
		if not valid_membership:
			frappe.throw("The member does not have a valid membership.")


