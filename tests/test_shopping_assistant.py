"""Focused tests for catalog retrieval and private chat history."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd

from backend import shopping_assistant as assistant


class ShoppingAssistantTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.history_path = Path(self.temp_dir.name) / "chat-history.sqlite3"
        self.path_patch = patch.object(assistant, "CHAT_HISTORY_PATH", self.history_path)
        self.path_patch.start()
        self.catalog_patch = patch.object(
            assistant,
            "get_products_df",
            return_value=pd.DataFrame(
                [
                    {
                        "name": "Apple",
                        "category": "Fruit",
                        "price": 2.5,
                        "stock": 7,
                        "description": "Fresh red apple",
                        "sku": "APPLE-1",
                    },
                    {
                        "name": "Banana",
                        "category": "Fruit",
                        "price": 1.5,
                        "stock": 0,
                        "description": "Yellow banana",
                        "sku": "BANANA-1",
                    },
                    {
                        "name": "Tea",
                        "category": "Drinks",
                        "price": 4.0,
                        "stock": 12,
                        "description": "Black tea",
                        "sku": "TEA-1",
                    },
                    {
                        "name": "HI TEC ALPINE HAND WARMER",
                        "category": "Candles",
                        "price": 2.11,
                        "stock": 8,
                        "description": "Hand warmer",
                        "sku": "HAND-WARMER-1",
                    },
                    {
                        "name": "MILK MAIDS MUG",
                        "category": "Kitchen",
                        "price": 5.25,
                        "stock": 13,
                        "description": "Imported from Online Retail dataset",
                        "sku": "MILK-MAIDS-MUG",
                    },
                    {
                        "name": "MILK PAN BLUE POLKADOT",
                        "category": "Kitchen",
                        "price": 8.5,
                        "stock": 7,
                        "description": "Imported from Online Retail dataset",
                        "sku": "MILK-PAN-BLUE",
                    },
                    {
                        "name": "MILK PAN RED POLKADOT",
                        "category": "Kitchen",
                        "price": 7.5,
                        "stock": 9,
                        "description": "Imported from Online Retail dataset",
                        "sku": "MILK-PAN-RED",
                    },
                ]
            ),
        )
        self.catalog_mock = self.catalog_patch.start()

    def tearDown(self):
        self.catalog_patch.stop()
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_search_uses_live_product_fields_and_applies_gbp_budget(self):
        result = assistant.prepare_turn("Show available apples under £3")

        self.assertEqual(result["kind"], "products")
        self.assertEqual(
            result["products"],
            [
                {
                    "name": "Apple",
                    "category": "Fruit",
                    "price": 2.5,
                    "stock": 7,
                    "description": "Fresh red apple",
                    "sku": "APPLE-1",
                }
            ],
        )

    def test_rupee_budget_is_not_falsely_converted_or_applied(self):
        result = assistant.prepare_turn("Show apples under ₹3")

        self.assertTrue(result["currency_mismatch"])
        self.assertEqual(result["products"][0]["name"], "Apple")
        self.assertEqual(result["products"][0]["price"], 2.5)

    def test_budget_only_recommendation_returns_live_catalog_records(self):
        result = assistant.prepare_turn("Show in-stock items under £5")

        self.assertEqual(result["kind"], "products")
        self.assertTrue(result["products"])
        self.assertTrue(all(item["stock"] > 0 for item in result["products"]))
        self.assertTrue(all(item["price"] <= 5 for item in result["products"]))

    def test_cart_recommendations_return_related_live_products(self):
        context = {
            "username": "alice",
            "cart_items": [{"name": "Apple", "quantity": 1}],
            "cart_recommendations": [{"name": "Tea"}],
            "market_basket_rules": [],
        }
        with patch.object(assistant, "_load_recent_past_orders", return_value=[]):
            result = assistant.prepare_turn(
                "Recommend products for my cart",
                context=context,
            )

        self.assertEqual([item["name"] for item in result["products"]], ["Tea"])
        self.assertEqual(result["context"]["recommendation_products"], result["products"])
        self.assertEqual(result["context"]["catalog_matches"], result["products"])
        self.assertEqual(result["context"]["recommendation_source"], "cart")
        self.assertEqual(result["context"]["current_cart"][0]["name"], "Apple")
        self.assertEqual(result["context"]["past_orders"], [])

    def test_order_recommendations_use_past_order_apriori_matches(self):
        context = {
            "username": "alice",
            "cart_items": [],
            "market_basket_rules": [
                {
                    "antecedent": ["Apple"],
                    "consequent": ["Tea"],
                    "support": 0.1,
                    "confidence": 0.8,
                    "lift": 1.5,
                }
            ],
        }
        past_orders = [
            {
                "purchased_at": "2026-01-01",
                "items": [{"name": "Apple", "quantity": 2}],
            }
        ]
        with patch.object(
            assistant, "_load_recent_past_orders", return_value=past_orders
        ):
            result = assistant.prepare_turn(
                "Suggest products based on my order history",
                context=context,
            )

        self.assertEqual([item["name"] for item in result["products"]], ["Tea"])
        self.assertEqual(result["context"]["recommendation_products"], result["products"])
        self.assertEqual(result["context"]["catalog_matches"], result["products"])
        self.assertEqual(result["context"]["recommendation_source"], "past_orders")
        self.assertEqual(result["context"]["past_orders"], past_orders)

    def test_order_recommendations_use_related_products_when_rules_are_missing(self):
        context = {
            "username": "alice",
            "cart_items": [],
            "market_basket_rules": None,
        }
        past_orders = [
            {"items": [{"name": "Apple", "quantity": 1}]}
        ]
        with (
            patch.object(
                assistant, "_load_recent_past_orders", return_value=past_orders
            ),
            patch.object(
                assistant, "_load_related_product_names", return_value=["Tea"]
            ),
        ):
            result = assistant.prepare_turn(
                "Recommend something based on my order",
                context=context,
            )

        self.assertEqual([item["name"] for item in result["products"]], ["Tea"])
        self.assertEqual(result["context"]["recommendation_products"], result["products"])
        self.assertEqual(result["context"]["catalog_matches"], result["products"])
        self.assertEqual(result["context"]["recommendation_source"], "past_orders")

    def test_empty_cart_and_order_use_popular_in_stock_products(self):
        context = {"username": "alice", "cart_items": []}
        with (
            patch.object(assistant, "_load_recent_past_orders", return_value=[]),
            patch.object(
                assistant,
                "_load_popular_product_names",
                return_value=["Banana", "Tea", "Apple"],
            ),
        ):
            result = assistant.prepare_turn(
                "Recommend some popular products",
                context=context,
            )

        self.assertEqual([item["name"] for item in result["products"]], ["Tea", "Apple"])
        self.assertEqual(
            result["context"]["recommendation_source"], "popular_products"
        )
        self.assertEqual(result["context"]["recommendation_products"], result["products"])
        self.assertEqual(result["context"]["catalog_matches"], result["products"])
        self.assertTrue(all(item["stock"] > 0 for item in result["products"]))

    def test_recent_order_loader_uses_user_bills_to_fetch_transaction_items(self):
        purchases = pd.DataFrame(
            [
                {
                    "BillNo": "BILL-1",
                    "ItemCount": 2,
                    "TotalAmount": 7.5,
                    "PurchasedAt": "2026-01-01",
                }
            ]
        )
        transaction_items = pd.DataFrame(
            [{"BillNo": "BILL-1", "Itemname": "Apple", "Quantity": 2}]
        )
        connection = SimpleNamespace(close=lambda: None)
        with (
            patch.object(
                assistant, "get_user_purchases_df", return_value=purchases
            ) as purchase_loader,
            patch.object(assistant, "get_db_connection", return_value=connection),
            patch.object(
                assistant.pd,
                "read_sql_query",
                return_value=transaction_items,
            ) as read_sql,
        ):
            orders = assistant._load_recent_past_orders("alice")

        self.assertEqual(orders[0]["items"], [{"name": "Apple", "quantity": 2}])
        self.assertEqual(orders[0]["total_amount_gbp"], 7.5)
        purchase_loader.assert_called_once_with("alice")
        self.assertIn("WHERE BillNo IN (%s)", read_sql.call_args.args[0])
        self.assertEqual(read_sql.call_args.kwargs["params"], ("BILL-1",))

    def test_stock_check_keeps_matching_out_of_stock_product(self):
        result = assistant.prepare_turn("Is Banana in stock?")

        self.assertEqual(result["kind"], "products")
        self.assertEqual(len(result["products"]), 1)
        self.assertEqual(result["products"][0]["stock"], 0)

    def test_available_product_search_excludes_out_of_stock_matches(self):
        result = assistant.prepare_turn("Show available apples and bananas")

        self.assertEqual([item["name"] for item in result["products"]], ["Apple"])

    def test_short_greetings_are_not_product_intent(self):
        for message in (
            "hi",
            "hello",
            "hey",
            "thanks",
            "ok",
            "bye",
            "how are you",
        ):
            with self.subTest(message=message):
                self.assertFalse(assistant.should_show_products(message))

        self.assertTrue(assistant.should_show_products("show candles"))
        self.assertTrue(assistant.should_show_products("recommend a combo"))
        self.assertTrue(assistant.should_show_products("is tea in stock"))
        self.assertTrue(assistant.should_show_products("MILK MAIDS MUG"))
        self.assertTrue(assistant.should_show_products("under £10"))

    def test_exact_product_names_rank_first_and_keep_exact_catalog_fields(self):
        result = assistant.prepare_turn(
            "MILK PAN BLUE POLKADOT how many stocks?"
        )

        self.assertEqual(
            result["products"][0],
            {
                "name": "MILK PAN BLUE POLKADOT",
                "category": "Kitchen",
                "price": 8.5,
                "stock": 7,
                "description": "Imported from Online Retail dataset",
                "sku": "MILK-PAN-BLUE",
            },
        )
        self.assertEqual(result["products"], result["context"]["catalog_matches"])

    def test_product_name_lookup_ignores_question_words(self):
        result = assistant.prepare_turn("MILK MAIDS MUG how much is the price?")

        self.assertEqual([item["name"] for item in result["products"]], ["MILK MAIDS MUG"])

    def test_category_lookup_returns_only_matching_category_products(self):
        result = assistant.prepare_turn("Kitchen items")

        self.assertTrue(result["products"])
        self.assertTrue(
            all(item["category"] == "Kitchen" for item in result["products"])
        )
        self.assertEqual(result["products"], result["context"]["catalog_matches"])
        self.assertLessEqual(len(result["products"]), 5)

    def test_unknown_product_uses_live_categories_without_inventing_a_match(self):
        result = assistant.prepare_turn("Do you have rice?")

        self.assertEqual(result["kind"], "support")
        self.assertEqual(result["products"], [])
        self.assertEqual(result["context"]["catalog_matches"], [])
        self.assertEqual(
            result["context"]["available_categories"],
            ["Candles", "Drinks", "Fruit", "Kitchen"],
        )
        self.assertEqual(result["context"]["catalog_examples"], [])

    def test_greeting_is_sent_as_a_conversational_turn(self):
        self.catalog_mock.reset_mock()
        result = assistant.prepare_turn("hi")

        self.assertEqual(result["kind"], "support")
        self.assertIsNone(result["reply"])
        self.assertEqual(result["products"], [])
        self.catalog_mock.assert_not_called()

    def test_greeting_token_does_not_match_product_name_fragment(self):
        result = assistant.prepare_turn("Show hi")

        self.assertEqual(result["products"], [])
        self.assertEqual(result["context"]["catalog_matches"], [])

    def test_catalog_failure_keeps_a_support_turn_available(self):
        with patch.object(
            assistant,
            "get_products_df",
            side_effect=RuntimeError("database unavailable"),
        ):
            result = assistant.prepare_turn("Show tea")

        self.assertEqual(result["kind"], "support")
        self.assertEqual(result["products"], [])
        self.assertEqual(
            result["context"]["data_availability"]["catalog"], "unavailable"
        )
        self.assertEqual(
            result["context_errors"],
            ["product catalog: RuntimeError: database unavailable"],
        )

    def test_chat_history_is_scoped_to_the_signed_in_user(self):
        alice_conversation = assistant.create_conversation("alice")
        assistant.save_user_message("alice", alice_conversation, "Find apples")
        assistant.save_assistant_message(
            "alice",
            alice_conversation,
            "Here is a current match.",
            products=[{"name": "Apple", "price": 2.5, "stock": 7}],
        )

        self.assertEqual(len(assistant.get_messages("alice", alice_conversation)), 2)
        self.assertEqual(assistant.get_messages("bob", alice_conversation), [])
        self.assertEqual(assistant.list_conversations("bob"), [])

    def test_user_cannot_append_to_another_users_conversation(self):
        conversation_id = assistant.create_conversation("alice")

        with self.assertRaisesRegex(ValueError, "not found"):
            assistant.save_user_message("bob", conversation_id, "Show apples")

    def test_user_cannot_delete_another_users_conversation(self):
        conversation_id = assistant.create_conversation("alice")

        with self.assertRaisesRegex(ValueError, "not found"):
            assistant.delete_conversation("bob", conversation_id)

        self.assertEqual(len(assistant.list_conversations("alice")), 1)

    def test_clear_conversation_only_deletes_the_signed_in_users_chat(self):
        conversation_id = assistant.create_conversation("alice")

        assistant.clear_conversation("bob", conversation_id)
        self.assertEqual(len(assistant.list_conversations("alice")), 1)

        assistant.clear_conversation("alice", conversation_id)
        self.assertEqual(assistant.list_conversations("alice"), [])

    def test_return_policy_is_not_guessed(self):
        result = assistant.prepare_turn("What is the return policy?")

        self.assertEqual(result["kind"], "fixed")
        self.assertIn("doesn’t specify", result["reply"])

    def test_omniroute_text_chunks_are_streamed(self):
        turn = {
            "kind": "support",
            "products": [],
            "context": {
                "role": "admin",
                "inventory": {"out_of_stock_count": 2},
                "current_cart": [{"name": "Apple", "quantity": 1}],
                "past_orders": [{"items": [{"name": "Tea", "quantity": 2}]}],
            },
        }
        history = [
            {"role": "user", "content": "Check current inventory", "products": []},
            {"role": "assistant", "content": "I can check that.", "products": []},
        ]
        with patch.dict(
            assistant.os.environ,
            {
                "OMNIROUTE_API_KEY": "test-omniroute-key",
                "OMNIROUTE_BASE_URL": "",
                "OMNIROUTE_MODEL": "",
            },
        ):
            with patch("openai.OpenAI") as client_class:
                client_class.return_value.chat.completions.create.return_value = [
                    SimpleNamespace(
                        choices=[SimpleNamespace(delta=SimpleNamespace(content="Hello "))]
                    ),
                    SimpleNamespace(
                        choices=[SimpleNamespace(delta=SimpleNamespace(content="there."))]
                    ),
                ]
                chunks = list(
                    assistant.stream_response(
                        "Hi",
                        history,
                        turn,
                    )
                )
                request = client_class.return_value.chat.completions.create.call_args

        self.assertEqual(chunks, ["Hello ", "there."])
        self.assertEqual(request.kwargs["model"], "rkai")
        self.assertEqual(request.kwargs["max_tokens"], 700)
        self.assertTrue(request.kwargs["stream"])
        self.assertEqual(client_class.call_args.kwargs["api_key"], "test-omniroute-key")
        self.assertEqual(
            client_class.call_args.kwargs["base_url"],
            "http://localhost:20128/v1",
        )
        self.assertEqual(
            [message["role"] for message in request.kwargs["messages"]],
            ["system", "user", "assistant", "user"],
        )
        system_instruction = request.kwargs["messages"][0]["content"]
        self.assertIn("Admin Mode", system_instruction)
        self.assertIn("out_of_stock_count", system_instruction)
        context_payload = json.loads(
            system_instruction.split(
                "Verified live application context for this turn (JSON):\n",
                1,
            )[1]
        )
        self.assertEqual(context_payload["current_cart"][0]["name"], "Apple")
        self.assertEqual(context_payload["past_orders"][0]["items"][0]["name"], "Tea")

    def test_omniroute_api_exception_message_is_preserved_and_key_redacted(self):
        api_key = "private-omniroute-test-key"
        with patch.dict(assistant.os.environ, {"OMNIROUTE_API_KEY": api_key}):
            with patch("openai.OpenAI") as client_class:
                client_class.return_value.chat.completions.create.side_effect = (
                    RuntimeError(f"invalid key: {api_key}")
                )
                with self.assertRaises(assistant.AssistantError) as raised:
                    list(
                        assistant.stream_response(
                            "Hello",
                            [],
                            {"kind": "support", "products": [], "context": {}},
                        )
                    )

        self.assertEqual(str(raised.exception), "invalid key: [redacted]")
        self.assertNotIn(api_key, str(raised.exception))


if __name__ == "__main__":
    unittest.main()
