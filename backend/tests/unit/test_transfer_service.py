import uuid
from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from fastapi import HTTPException

from app.models.transaction import TransactionType
from app.schemas.transaction import TransferCreate, TransferUpdate


def _make_account(account_id: uuid.UUID | None = None):
    a = MagicMock()
    a.id = account_id or uuid.uuid4()
    return a


def _make_transfer_leg(
    leg_id: uuid.UUID | None = None,
    account_id: uuid.UUID | None = None,
    peer_id: uuid.UUID | None = None,
    peer_account_id: uuid.UUID | None = None,
    tx_type: TransactionType = TransactionType.expense,
    amount: Decimal = Decimal("100.00"),
):
    t = MagicMock()
    t.id = leg_id or uuid.uuid4()
    t.account_id = account_id or uuid.uuid4()
    t.type = tx_type.value
    t.amount = amount
    t.date = date.today()
    t.note = None
    t.category = None
    t.transfer_peer_id = peer_id
    peer = MagicMock() if peer_id else None
    if peer:
        peer.id = peer_id
        peer.account_id = peer_account_id or uuid.uuid4()
    t.transfer_peer = peer
    t.created_at = MagicMock()
    t.updated_at = MagicMock()
    return t


@pytest.mark.unit
class TestTransferServiceCreate:
    async def test_create_transfer_happy_path(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        source_id = uuid.uuid4()
        dest_id = uuid.uuid4()
        source_account = _make_account(source_id)
        dest_account = _make_account(dest_id)

        mock_account_repo.get_by_id = AsyncMock(side_effect=[source_account, dest_account])

        expense_leg = _make_transfer_leg(
            account_id=source_id,
            peer_id=uuid.uuid4(),
            peer_account_id=dest_id,
            tx_type=TransactionType.expense,
        )
        mock_transaction_repo.create_transfer_pair = AsyncMock(return_value=expense_leg)

        service = TransferService(mock_transaction_repo, mock_account_repo)
        data = TransferCreate(
            destination_account_id=dest_id,
            amount=Decimal("100.00"),
            date=date.today(),
        )

        result = await service.create_transfer(source_id, data)
        assert result is not None

    async def test_create_transfer_self_transfer_raises_422(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        account_id = uuid.uuid4()
        mock_account_repo.get_by_id = AsyncMock(return_value=_make_account(account_id))

        service = TransferService(mock_transaction_repo, mock_account_repo)
        data = TransferCreate(
            destination_account_id=account_id,
            amount=Decimal("50.00"),
            date=date.today(),
        )

        with pytest.raises(HTTPException) as exc:
            await service.create_transfer(account_id, data)
        assert exc.value.status_code == 422

    async def test_create_transfer_source_not_found_raises_404(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        mock_account_repo.get_by_id = AsyncMock(return_value=None)

        service = TransferService(mock_transaction_repo, mock_account_repo)
        data = TransferCreate(
            destination_account_id=uuid.uuid4(),
            amount=Decimal("50.00"),
            date=date.today(),
        )

        with pytest.raises(HTTPException) as exc:
            await service.create_transfer(uuid.uuid4(), data)
        assert exc.value.status_code == 404

    async def test_create_transfer_destination_not_found_raises_404(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        source_id = uuid.uuid4()
        mock_account_repo.get_by_id = AsyncMock(side_effect=[_make_account(source_id), None])

        service = TransferService(mock_transaction_repo, mock_account_repo)
        data = TransferCreate(
            destination_account_id=uuid.uuid4(),
            amount=Decimal("50.00"),
            date=date.today(),
        )

        with pytest.raises(HTTPException) as exc:
            await service.create_transfer(source_id, data)
        assert exc.value.status_code == 404


@pytest.mark.unit
class TestTransferServiceUpdate:
    async def test_update_transfer_syncs_both_legs(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        source_id = uuid.uuid4()
        peer_id = uuid.uuid4()
        dest_id = uuid.uuid4()

        source_leg = _make_transfer_leg(
            account_id=source_id, peer_id=peer_id, peer_account_id=dest_id
        )
        updated_leg = _make_transfer_leg(
            account_id=source_id, peer_id=peer_id, peer_account_id=dest_id, amount=Decimal("200.00")
        )
        mock_transaction_repo.get_by_id = AsyncMock(return_value=source_leg)
        mock_transaction_repo.update_transfer_pair = AsyncMock(return_value=updated_leg)

        service = TransferService(mock_transaction_repo, mock_account_repo)
        result = await service.update_transfer(source_id, source_leg.id, TransferUpdate(amount=Decimal("200.00")))
        assert result is not None

    async def test_update_transfer_wrong_account_raises_404(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        source_leg = _make_transfer_leg(account_id=uuid.uuid4(), peer_id=uuid.uuid4())
        mock_transaction_repo.get_by_id = AsyncMock(return_value=source_leg)

        service = TransferService(mock_transaction_repo, mock_account_repo)
        with pytest.raises(HTTPException) as exc:
            await service.update_transfer(uuid.uuid4(), source_leg.id, TransferUpdate(amount=Decimal("10.00")))
        assert exc.value.status_code == 404

    async def test_update_non_transfer_raises_404(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        account_id = uuid.uuid4()
        regular_tx = _make_transfer_leg(account_id=account_id, peer_id=None)
        regular_tx.transfer_peer_id = None
        regular_tx.transfer_peer = None
        mock_transaction_repo.get_by_id = AsyncMock(return_value=regular_tx)

        service = TransferService(mock_transaction_repo, mock_account_repo)
        with pytest.raises(HTTPException) as exc:
            await service.update_transfer(account_id, regular_tx.id, TransferUpdate(amount=Decimal("10.00")))
        assert exc.value.status_code == 404


@pytest.mark.unit
class TestTransferServiceDelete:
    async def test_delete_transfer_removes_both_legs(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        source_id = uuid.uuid4()
        peer_id = uuid.uuid4()
        source_leg = _make_transfer_leg(account_id=source_id, peer_id=peer_id)

        mock_transaction_repo.get_by_id = AsyncMock(return_value=source_leg)
        mock_transaction_repo.delete_transfer_pair = AsyncMock()

        service = TransferService(mock_transaction_repo, mock_account_repo)
        await service.delete_transfer(source_id, source_leg.id)
        mock_transaction_repo.delete_transfer_pair.assert_called_once_with(source_leg.id, peer_id)

    async def test_delete_transfer_wrong_account_raises_404(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        source_leg = _make_transfer_leg(account_id=uuid.uuid4(), peer_id=uuid.uuid4())
        mock_transaction_repo.get_by_id = AsyncMock(return_value=source_leg)

        service = TransferService(mock_transaction_repo, mock_account_repo)
        with pytest.raises(HTTPException) as exc:
            await service.delete_transfer(uuid.uuid4(), source_leg.id)
        assert exc.value.status_code == 404

    async def test_delete_non_transfer_raises_404(self, mock_transaction_repo, mock_account_repo):
        from app.services.transfer_service import TransferService

        account_id = uuid.uuid4()
        regular_tx = _make_transfer_leg(account_id=account_id, peer_id=None)
        regular_tx.transfer_peer_id = None
        mock_transaction_repo.get_by_id = AsyncMock(return_value=regular_tx)

        service = TransferService(mock_transaction_repo, mock_account_repo)
        with pytest.raises(HTTPException) as exc:
            await service.delete_transfer(account_id, regular_tx.id)
        assert exc.value.status_code == 404
