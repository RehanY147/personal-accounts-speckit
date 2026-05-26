import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.category import Category
from app.repositories.base_repository import BaseRepository
from app.schemas.category import CategoryRead


class CategoryRepository(BaseRepository[Category]):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: uuid.UUID) -> Category | None:
        result = await self._session.execute(select(Category).where(Category.id == entity_id))
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Category]:
        result = await self._session.execute(select(Category))
        return list(result.scalars().all())

    async def create(self, data: dict) -> Category:
        category = Category(**data)
        self._session.add(category)
        await self._session.commit()
        await self._session.refresh(category)
        return category

    async def update(self, entity_id: uuid.UUID, data: dict) -> Category | None:
        category = await self.get_by_id(entity_id)
        if category is None:
            return None
        for key, value in data.items():
            setattr(category, key, value)
        await self._session.commit()
        await self._session.refresh(category)
        return category

    async def get_all_as_tree(self) -> list[CategoryRead]:
        result = await self._session.execute(
            select(Category).where(Category.parent_id.is_(None)).order_by(Category.sort_order)
        )
        roots = list(result.scalars().all())
        tree = []
        for root in roots:
            children_result = await self._session.execute(
                select(Category).where(Category.parent_id == root.id).order_by(Category.sort_order)
            )
            children = list(children_result.scalars().all())
            child_reads = [
                CategoryRead(
                    id=c.id,
                    name=c.name,
                    color=root.color,
                    parent_id=c.parent_id,
                    sort_order=c.sort_order,
                    children=[],
                )
                for c in children
            ]
            tree.append(
                CategoryRead(
                    id=root.id,
                    name=root.name,
                    color=root.color,
                    parent_id=None,
                    sort_order=root.sort_order,
                    children=child_reads,
                )
            )
        return tree
