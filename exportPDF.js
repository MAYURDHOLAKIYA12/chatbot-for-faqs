import { jsPDF } from 'jspdf';

/**
 * Exports the current chat history array into a formatted PDF document.
 * Handles text wrapping, pagination, headers, dividers, and saves file locally.
 * 
 * @param {Array} messages - List of message objects to export.
 */
export function exportChatHistory(messages) {
  if (!messages || messages.length === 0) {
    console.warn("No chat history available to export.");
    return;
  }

  const doc = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'a4'
  });

  const pageHeight = doc.internal.pageSize.getHeight();
  const pageWidth = doc.internal.pageSize.getWidth();
  const margin = 20;
  const contentWidth = pageWidth - (margin * 2);
  let yPosition = 25;

  // Title Style
  doc.setFont("helvetica", "bold");
  doc.setFontSize(20);
  doc.setTextColor(37, 99, 235); // Blue Accent
  doc.text("FAQ Chatbot — Chat History", margin, yPosition);
  yPosition += 10;

  // Metadata block
  doc.setFont("helvetica", "normal");
  doc.setFontSize(10);
  doc.setTextColor(107, 114, 128); // Muted gray
  const exportDate = new Date().toLocaleString();
  doc.text(`Export Date: ${exportDate}`, margin, yPosition);
  yPosition += 8;

  // Divider Line
  doc.setDrawColor(229, 231, 235); // Border gray
  doc.setLineWidth(0.5);
  doc.line(margin, yPosition, pageWidth - margin, yPosition);
  yPosition += 10;

  // Render Messages
  messages.forEach((msg) => {
    // Parse time
    let formattedTime = "00:00";
    if (msg.timestamp) {
      try {
        const d = new Date(msg.timestamp);
        const hours = String(d.getHours()).padStart(2, '0');
        const minutes = String(d.getMinutes()).padStart(2, '0');
        formattedTime = `${hours}:${minutes}`;
      } catch (err) {
        formattedTime = "00:00";
      }
    }

    const roleName = msg.role === 'user' ? 'Student' : 'FAQ AI Assistant';
    const textLabel = `[${formattedTime}] ${roleName}: `;
    const messageContent = msg.content || "";

    // Set font based on role
    doc.setFont("helvetica", "bold");
    doc.setFontSize(10);
    doc.setTextColor(msg.role === 'user' ? 37 : 31, msg.role === 'user' ? 99 : 41, msg.role === 'user' ? 235 : 55);

    // Calculate vertical size
    const splitLabel = doc.splitTextToSize(textLabel, contentWidth);
    
    // Check page boundaries before printing label
    if (yPosition + (splitLabel.length * 5) > pageHeight - margin) {
      doc.addPage();
      yPosition = margin;
    }

    splitLabel.forEach((line) => {
      doc.text(line, margin, yPosition);
      yPosition += 5;
    });

    // Content body styling
    doc.setFont("helvetica", "normal");
    doc.setFontSize(10);
    doc.setTextColor(55, 65, 81); // Charcoal gray

    const splitContent = doc.splitTextToSize(messageContent, contentWidth);
    
    if (yPosition + (splitContent.length * 5) > pageHeight - margin) {
      doc.addPage();
      yPosition = margin;
    }

    splitContent.forEach((line) => {
      doc.text(line, margin, yPosition);
      yPosition += 5;
    });

    // Additional spacing between messages
    yPosition += 5;
  });

  // Footer page number stamp (multi-page fallback wrapper)
  const pageCount = doc.internal.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    doc.setFont("helvetica", "normal");
    doc.setFontSize(8);
    doc.setTextColor(156, 163, 175);
    doc.text(`Page ${i} of ${pageCount}`, pageWidth - margin - 15, pageHeight - 10);
  }

  // Save document
  const fileDate = new Date().toISOString().split('T')[0];
  doc.save(`chat-history-${fileDate}.pdf`);
}
