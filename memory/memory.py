"""Long-term memory system for Friday."""

from datetime import datetime, timezone
from enum import StrEnum
from uuid import uuid4

import chromadb
import ollama
from pydantic import BaseModel, Field


MEMORY_REVIEW_INTERVAL = 10
CHAT_MODEL = "qwen2.5vl"
EMBEDDING_MODEL = "embeddinggemma"
DATABASE_PATH = "./friday_memory"


class MemoryType(StrEnum):
    """Types of long-term memories Friday can store."""

    EPISODIC = "episodic"
    SEMANTIC = "semantic"
    KNOWLEDGE = "knowledge"


class ChatMessage(BaseModel):
    """One message from the user or assistant."""

    role: str
    content: str


class ExtractedMemory(BaseModel):
    """One memory selected from the conversation."""

    content: str = Field(
        min_length=1,
        description="A clear, standalone fact or event worth remembering.",
    )

    memory_type: MemoryType

    importance: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
    )


class MemoryReview(BaseModel):
    """The result of reviewing recent conversation messages."""

    memories: list[ExtractedMemory] = Field(default_factory=list)


class MemoryManager:
    """Reviews conversations and stores important memories in ChromaDB."""

    def __init__(self) -> None:
        self.client = chromadb.PersistentClient(path=DATABASE_PATH)

        self.collection = self.client.get_or_create_collection(
            name="memories",
            metadata={
                "description": "Friday's long-term memories",
            },
        )

        self.pending_exchanges: list[list[ChatMessage]] = []

    def add_exchange(
        self,
        user_message: str,
        assistant_response: str,
    ) -> list[ExtractedMemory]:
        """
        Add one user-assistant exchange.

        After ten exchanges, review them and store important memories.
        """

        exchange = [
            ChatMessage(role="user", content=user_message),
            ChatMessage(role="assistant", content=assistant_response),
        ]

        self.pending_exchanges.append(exchange)

        if len(self.pending_exchanges) < MEMORY_REVIEW_INTERVAL:
            return []

        memories = self._review_pending_exchanges()
        self._store_memories(memories)

        self.pending_exchanges.clear()

        return memories

    def _review_pending_exchanges(self) -> list[ExtractedMemory]:
        """Ask the chat model what should be remembered."""

        conversation = self._format_pending_exchanges()

        prompt = f"""
You are the long-term memory manager for a personal AI assistant.

Review the conversation below and extract only information that would
be genuinely useful in future conversations.

Memory types:

episodic:
Something that happened at a particular time.
Example: "The user completed the computer-control loop on August 7, 2026."

semantic:
A lasting fact, preference, goal, relationship, or project decision.
Example: "Friday uses Ollama and Qwen2.5-VL."

knowledge:
Useful information, explanations, project architecture, or learned material.
Example: "Friday validates model actions with Pydantic before execution."

Rules:

- Do not store greetings, jokes, temporary wording, or unimportant details.
- Do not store the assistant's suggestions as facts unless the user agreed.
- Write each memory as a complete standalone statement.
- Return an empty memories list when nothing deserves long-term storage.
- Avoid saving the same fact more than once.

Conversation:

{conversation}
"""

        response = ollama.chat(
            model=CHAT_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            format=MemoryReview.model_json_schema(),
        )

        review = MemoryReview.model_validate_json(
            response["message"]["content"]
        )

        return review.memories

    def _format_pending_exchanges(self) -> str:
        """Convert the pending exchanges into readable conversation text."""

        lines: list[str] = []

        for exchange_number, exchange in enumerate(
            self.pending_exchanges,
            start=1,
        ):
            lines.append(f"Exchange {exchange_number}:")

            for message in exchange:
                speaker = (
                    "User"
                    if message.role == "user"
                    else "Assistant"
                )

                lines.append(f"{speaker}: {message.content}")

            lines.append("")

        return "\n".join(lines)

    def _create_embedding(self, text: str) -> list[float]:
        """Create one embedding using Ollama."""

        response = ollama.embed(
            model=EMBEDDING_MODEL,
            input=text,
        )

        return response["embeddings"][0]

    def _store_memories(
        self,
        memories: list[ExtractedMemory],
    ) -> None:
        """Create embeddings and store selected memories in ChromaDB."""

        if not memories:
            return

        ids: list[str] = []
        documents: list[str] = []
        embeddings: list[list[float]] = []
        metadatas: list[dict[str, str | float]] = []

        created_at = datetime.now(timezone.utc).isoformat()

        for memory in memories:
            ids.append(str(uuid4()))
            documents.append(memory.content)
            embeddings.append(
                self._create_embedding(memory.content)
            )

            metadatas.append(
                {
                    "memory_type": memory.memory_type.value,
                    "importance": memory.importance,
                    "source": "conversation",
                    "created_at": created_at,
                }
            )

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def count_memories(self) -> int:
        """Return the number of memories stored in ChromaDB."""

        return self.collection.count()

    def get_all_memories(self) -> dict:
        """Return every stored memory for testing."""

        return self.collection.get(
            include=["documents", "metadatas"],
        )