from app.repositories.category_repository import CategoryRepository
from app.schemas.category import CategoryRead


class CategoryService:
    def __init__(self, repository: CategoryRepository) -> None:
        self._repository = repository

    async def get_category_tree(self) -> list[CategoryRead]:
        return await self._repository.get_all_as_tree()
