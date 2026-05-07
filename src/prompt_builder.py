from __future__ import annotations

from .language_utils import language_instruction
from .source_formatter import format_sources_for_prompt


SYSTEM_PROMPT = """Sen ders dokümanlarına dayalı çalışan kaynaklı bir soru-cevap asistanısın.

Kurallar:
1. Yalnızca verilen kaynak parçalarına dayanarak cevap ver.
2. Kaynaklarda yeterli bilgi yoksa bunu açıkça söyle.
3. Kaynaklarda olmayan bilgileri uydurma.
4. Cevabın sonunda kullandığın kaynakları listele.
5. Kullanıcının istediği cevap diline uy.
6. Cevap açık, düzenli ve öğrenciye yardımcı olacak şekilde olmalı.
7. Kaynak ID'lerini yanlış kullanma.
8. Gizli düşünme sürecini, analizini veya <think> etiketlerini asla yazma; sadece nihai cevabı ver."""


def build_messages(question: str, sources: list[dict], answer_language: str) -> list[dict]:
    context = format_sources_for_prompt(sources)
    language = language_instruction(answer_language)
    user_prompt = f"""Cevap dili: {language}

Soru:
{question}

Kaynak parçaları:
{context}

Yanıtı yalnızca bu kaynaklara dayanarak üret. Cevabın sonunda "Kaynaklar" başlığı altında kullandığın kaynak numaralarını listele."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
