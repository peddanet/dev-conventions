-- codeblocks.lua - pandoc filter for the PDF of the handover (dev-conventions bundle).
-- Every code block: grey background, small monospace font, no line wrapping (a line
-- runs past the margin rather than break, so it can be copied as it is). A block of
-- at most MAX_LINES lines is kept on one page; longer blocks may continue on the next.
local MAX_LINES = 48

function CodeBlock(block)
  local text = block.text
  local lines = select(2, text:gsub("\n", "\n")) + 1
  local body = "\\begin{snugshade}\n\\begin{Verbatim}[fontsize=\\scriptsize]\n"
    .. text .. "\n\\end{Verbatim}\n\\end{snugshade}"
  if lines <= MAX_LINES then
    body = "\\par\\noindent\\begin{minipage}{\\linewidth}\n" .. body .. "\n\\end{minipage}\\par"
  end
  return pandoc.RawBlock("latex", body)
end
