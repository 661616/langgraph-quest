import os
import httpx
from dotenv import load_dotenv
from typing import Annotated, TypedDict

load_dotenv()

class CurrencyState(TypedDict):
    messages = Annotated(list, "对话消息列表")
    exchange_data = Annotated(dict, "汇率数据")
