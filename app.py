import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
from PIL import Image, ImageDraw
import pandas as pd
import math, os, io, base64, html
from reports import make_pdf
from datetime import datetime
from google import genai
from google.genai import types

ROOT = Path(__file__).parent
CATALOG_BACKUP = '77u/YnJhbmQsbmFtZSxjYXRlZ29yeSxwdXJwb3NlLGNvbnN1bXB0aW9uLHVuaXQscGFja2FnZV9zaXplLHByaWNlX2t6dCxzb3VyY2VfdXJsLHZlcmlmaWNhdGlvbl9zdGF0dXMscHJpY2Vfc291cmNlLHByaWNlX2RhdGUKS25hdWYsUm90YmFuZCzQqNGC0YPQutCw0YLRg9GA0LrQsCzQktGL0YDQsNCy0L3QuNCy0LDQvdC40LUg0YHRgtC10L07INGB0LvQvtC5IDEwINC80LwsOC41LGtnLDMwLDM0MDAsaHR0cHM6Ly9rbmF1Zi5jb20vcnUtS1ovcC9wcm9kdWt0L2tuYXVmLXJvdGJhbmQtMTAwMDFfMDI2OCxkZW1vLCwKS25hdWYsRnVnZW4s0KjQv9Cw0LrQu9GR0LLQutCwLNCX0LDQtNC10LvQutCwINGB0YLRi9C60L7QsiDQk9Ca0JssMC4yNSxrZywyNSw0MzAwLGh0dHBzOi8va25hdWYuY29tL3J1LUtaL3AvcHJvZHVrdC9rbmF1Zi1mdWdlbi0yMDgwNF8wMjY4LGRlbW8sLApLbmF1ZizQk9Ch0J8t0JAs0JPQuNC/0YHQvtC60LDRgNGC0L7QvSwi0JLQvdGD0YLRgNC10L3QvdGP0Y8g0L7QsdC70LjRhtC+0LLQutCwOyDQu9C40YHRgiAyNTAww5cxMjAww5cxMiw1INC80Lw7IDMg0LzCsiDQvdCwINC70LjRgdGCOyDRgNCw0YHRhdC+0LQg0LvQuNGB0YLQvtCyINC90LAg0LzCsiDQsdC10Lcg0YDQsNGB0LrRgNC+0Y8iLDAuMzMzMzMzLHBjcywxLDUyMDAsaHR0cHM6Ly9rbmF1Zi5jb20vcnUtS1ovcC9wcm9kdWt0L2dpcHNvdmF5YS1zdHJvaXRlbG5heWEtcGxpdGEtb2J5Y2huYXlhLWdzcC1hLTEyLTUtbW0tMTAwMDNfMDI2OCxkZW1vLCwKQ2VyZXNpdCxDTSAxMSzQn9C70LjRgtC+0YfQvdGL0Lkg0LrQu9C10Lks0KPQutC70LDQtNC60LAg0L/Qu9C40YLQutC4OyDRg9GC0L7Rh9C90LjRgtGMINCy0LXRgNGB0LjRjiDQv9GA0L7QtNGD0LrRgtCwIChDTSAxMSBQbHVzINC/0YDQtdC00YHRgtCw0LLQu9C10L0g0LIg0LrQsNGC0LDQu9C+0LPQtSDQoNCaKSwzLjUsa2csMjUsNDUwMCxodHRwczovL2t6LmNlcmVzaXQuY29tL3Byb2R1a3R5L3BsaXRvY25hamEtb2JsaWNvdmthL2tsZWktZGxqYS1wbGl0a2kvcHJvZHVrdHkuaHRtbC9jZXJlc2l0LWNtLTExLXBsdXMvU0FQXzAyMDFTQUMwMTNTMy5odG1sLGRlbW8sLApDZXJlc2l0LENUIDE3LNCT0YDRg9C90YLQvtCy0LrQsCzQk9C70YPQsdC+0LrQvtC/0YDQvtC90LjQutCw0Y7RidCw0Y8g0LPRgNGD0L3RgtC+0LLQutCwIFBST0ZJOyDRgNCw0YHRhdC+0LQg0LfQsNCy0LjRgdC40YIg0L7RgiDQvtGB0L3QvtCy0LDQvdC40Y8sMC4xNSxsLDEwLDcyMDAsaHR0cHM6Ly9rei5jZXJlc2l0LmNvbS90b3Zhcnktb25sYWpuL3ByYWptZXJ5LWktZHJ1Z2F5YS1wcm9kdWtjaXlhLmh0bWwsZGVtbywsCkNlcmVzaXQsQ1IgNjUs0JPQuNC00YDQvtC40LfQvtC70Y/RhtC40Y8s0JfQsNGJ0LjRgtCwINC80LjQvdC10YDQsNC70YzQvdGL0YUg0L7RgdC90L7QstCw0L3QuNC5LDMsa2csMjUsOTUwMCxodHRwczovL2t6LmNlcmVzaXQuY29tL3RvdmFyeS1vbmxham4vZ2lkcm9pem9seWFjaW9ubnllLWktc2Ftb3Z5cmF2bml2YXl1c2hpZXN5YS1zbWVzaS5odG1sLGRlbW8sLApTaWthLFNpa2FmbGV4LTExIEZDKyzQk9C10YDQvNC10YLQuNC6LCLQrdC70LDRgdGC0LjRh9C90YvQuSDQs9C10YDQvNC10YLQuNC6INC4INC60LvQtdC5OyDRgNCw0YHRhdC+0LQg0LfQsNCy0LjRgdC40YIg0L7RgiDQs9C10L7QvNC10YLRgNC40Lgg0YjQstCwOyDRg9GH0LXQsdC90YvQuSDQv9GA0LjQvNC10YA6IDAsMSDQuyDQvdCwINC8wrIg0YPRgdC70L7QstC90L7QuSDQv9C+0LLQtdGA0YXQvdC+0YHRgtC4IiwwLjEsbCwwLjMsNDIwMCxodHRwczovL2thei5zaWthLmNvbS9kbXMvZ2V0ZG9jdW1lbnQuZ2V0L2E5N2ZhMzQ1LWY3ZjctMzU3MS1hMzVmLTBmNDA3OTFiNTk1MC9NYXRlcmlhbHktZGx5YS11c3Ryb2lzdHZhLXBvbG92LWktbmFwb2xueWgtcG9rcnl0aWkucGRmLGRlbW8sLApTaWthLFNpa2FUb3AgU2VhbC0xMDcs0JPQuNC00YDQvtC40LfQvtC70Y/RhtC40Y8s0JfQsNGJ0LjRgtCwINC80LjQvdC10YDQsNC70YzQvdGL0YUg0L7RgdC90L7QstCw0L3QuNC5OyDRgNCw0YHRhdC+0LQg0LfQsNCy0LjRgdC40YIg0L7RgiDRgtC+0LvRidC40L3RiywzLGtnLDI1LDE4NTAwLGh0dHBzOi8va2F6LnNpa2EuY29tL3J1L3N0cm9pdGVsc3R2by9naWRyb2l6b2xqYWNpamEvc2lrYXRvcC1zZWFsLTEwNy5odG1sLGRlbW8sLApLbmF1ZixSb3RiYW5kIFBhc3RhIFByb2ZpLNCo0L/QsNC60LvRkdCy0LrQsCwi0KTQuNC90LjRiNC90LDRjyDQvtGC0LTQtdC70LrQsDsg0YHQu9C+0LkgMCwzINC80LwiLDAuNDgsa2csNSwxMDUwMCxodHRwczovL2tuYXVmLmNvbS9ydS1LWi9wL3Byb2R1a3Qva25hdWYtcm90YmFuZC1wYXN0YS1wcm9maS0yMDkyOV8wMjY4LGRlbW8sLApLbmF1ZizQkdC10YLQvtC60L7QvdGC0LDQutGCLNCT0YDRg9C90YLQvtCy0LrQsCzQn9C+0LTQs9C+0YLQvtCy0LrQsCDQvtGB0L3QvtCy0LDQvdC40Y87INGD0YHQu9C+0LLQuNGPINC/0L4g0LrQsNGC0LDQu9C+0LPRgywwLjM1LGtnLDUsMTY1MDAsaHR0cHM6Ly9rbmF1Zi5jb20vYXBpL2Rvd25sb2FkLWNlbnRlci92MS9hc3NldHMvODAzNGQ0YTQtOWEzMi00NDMwLWI2OWQtOWM0YmYwOTRiYzViP2NvdW50cnk9a3omZG93bmxvYWQ9dHJ1ZSZsb2NhbGU9a2stS1ojcGFnZT01LGRlbW8sLApLbmF1ZizQotC40YTQtdC90LPRgNGD0L3QtCzQk9GA0YPQvdGC0L7QstC60LAs0J/QvtC00LPQvtGC0L7QstC60LAg0L7RgdC90L7QstCw0L3QuNGPOyDRg9GB0LvQvtCy0LjRjyDQv9C+INC60LDRgtCw0LvQvtCz0YMsMC4xLGtnLDEwLDYwMDAsaHR0cHM6Ly9rbmF1Zi5jb20vYXBpL2Rvd25sb2FkLWNlbnRlci92MS9hc3NldHMvODAzNGQ0YTQtOWEzMi00NDMwLWI2OWQtOWM0YmYwOTRiYzViP2NvdW50cnk9a3omZG93bmxvYWQ9dHJ1ZSZsb2NhbGU9a2stS1ojcGFnZT01LGRlbW8sLApLbmF1ZizQk9GA0YPQvdC00LjRgNC80LjRgtGC0LXQu9GMLNCT0YDRg9C90YLQvtCy0LrQsCzQn9C+0LTQs9C+0YLQvtCy0LrQsCDQvtGB0L3QvtCy0LDQvdC40Y87INGD0YHQu9C+0LLQuNGPINC/0L4g0LrQsNGC0LDQu9C+0LPRgywwLjEsa2csMTAsODUwMCxodHRwczovL2tuYXVmLmNvbS9hcGkvZG93bmxvYWQtY2VudGVyL3YxL2Fzc2V0cy84MDM0ZDRhNC05YTMyLTQ0MzAtYjY5ZC05YzRiZjA5NGJjNWI/Y291bnRyeT1reiZkb3dubG9hZD10cnVlJmxvY2FsZT1ray1LWiNwYWdlPTUsZGVtbywsCkNlcmVzaXQsQ00gOSzQn9C70LjRgtC+0YfQvdGL0Lkg0LrQu9C10Lks0JrQtdGA0LDQvNC40YfQtdGB0LrQsNGPINC/0LvQuNGC0LrQsCwzLjUsa2csMjUsMzkwMCxodHRwczovL2t6LmNlcmVzaXQuY29tL3RvdmFyeS1vbmxham4vcGxpdG9jaG55ZS1rbGVpLWktZ2VybWV0aWtpLmh0bWwsZGVtbywsCkNlcmVzaXQsQ00gMTEgUGx1cyzQn9C70LjRgtC+0YfQvdGL0Lkg0LrQu9C10LksItCf0LvQuNGC0LrQsCDQtNC+IDI1INGB0LwsINC30YPQsSDRiNC/0LDRgtC10LvRjyA4INC80Lw7INC/0YDQuNC80LXRgCDQv9C+INGC0LXRhdC70LjRgdGC0YMgUlUsINGB0LLQtdGA0LjRgtGMINC80LXRgdGC0L3Rg9GOINCy0LXRgNGB0LjRjiIsMy42LGtnLDI1LDQ5MDAsaHR0cHM6Ly9kbS5oZW5rZWwtZGFtLmNvbS9pcy9jb250ZW50L2hlbmtlbC90ZHMtcnUtY2VyZXNpdC1jbTExcGRmI3BhZ2U9MixkZW1vLCwKQ2VyZXNpdCxDTSAxMizQn9C70LjRgtC+0YfQvdGL0Lkg0LrQu9C10Lks0JrRgNGD0L/QvdC+0YTQvtGA0LzQsNGC0L3QsNGPINC90LDQv9C+0LvRjNC90LDRjyDQv9C70LjRgtC60LAsNCxrZywyNSw1OTAwLGh0dHBzOi8va3ouY2VyZXNpdC5jb20vdG92YXJ5LW9ubGFqbi9wbGl0b2NobnllLWtsZWktaS1nZXJtZXRpa2kuaHRtbCxkZW1vLCwKQ2VyZXNpdCxDTSAxNCzQn9C70LjRgtC+0YfQvdGL0Lkg0LrQu9C10Lks0K3Qu9Cw0YHRgtC40YfQvdGL0Lkg0L/Qu9C40YLQvtGH0L3Ri9C5INC60LvQtdC5LDQsa2csMjUsNjgwMCxodHRwczovL2t6LmNlcmVzaXQuY29tL3Byb2R1a3R5L3BsaXRvY25hamEtb2JsaWNvdmthL2tsZWktZGxqYS1wbGl0a2kuaHRtbCxkZW1vLCwKQ2VyZXNpdCxDTSAxNizQn9C70LjRgtC+0YfQvdGL0Lkg0LrQu9C10Lks0JzQuNC90LXRgNCw0LvRjNC90LDRjyDQv9C70LjRgtC60LAsNCxrZywyNSw3OTAwLGh0dHBzOi8va3ouY2VyZXNpdC5jb20vdG92YXJ5LW9ubGFqbi9wbGl0b2NobnllLWtsZWktaS1nZXJtZXRpa2kuaHRtbCxkZW1vLCwKQ2VyZXNpdCxDTSAxMTUs0J/Qu9C40YLQvtGH0L3Ri9C5INC60LvQtdC5LNCc0YDQsNC80L7RgCDQuCDRgdGC0LXQutC70Y/QvdC90LDRjyDQvNC+0LfQsNC40LrQsCwzLjUsa2csMjUsOTIwMCxodHRwczovL2t6LmNlcmVzaXQuY29tL3RvdmFyeS1vbmxham4vcGxpdG9jaG55ZS1rbGVpLWktZ2VybWV0aWtpLmh0bWwsZGVtbywsCkNlcmVzaXQsQ1MgMjUs0JPQtdGA0LzQtdGC0LjQuiwi0KHQuNC70LjQutC+0L3QvtCy0YvQuSDQs9C10YDQvNC10YLQuNC6OyDRg9GH0LXQsdC90YvQuSDQv9GA0LjQvNC10YA6IDAsMSDQuyDQvdCwINC8wrIg0YPRgdC70L7QstC90L7QuSDQv9C+0LLQtdGA0YXQvdC+0YHRgtC4IiwwLjEsbCwwLjI4LDMyMDAsaHR0cHM6Ly9rei5jZXJlc2l0LmNvbS90b3Zhcnktb25sYWpuL3BsaXRvY2hueWUta2xlaS1pLWdlcm1ldGlraS5odG1sLGRlbW8sLApTaWthLE1vbm9zZWFsLTEwNyzQk9C40LTRgNC+0LjQt9C+0LvRj9GG0LjRjyzQk9C40LTRgNC+0LjQt9C+0LvRj9GG0LjRjyDRhtC10LzQtdC90YLQvdGL0YUg0L7RgdC90L7QstCw0L3QuNC5LDMsa2csMjUsMTQ1MDAsaHR0cHM6Ly9rYXouc2lrYS5jb20vcnUvc3Ryb2l0ZWxzdHZvL2dpZHJvaXpvbGphY2lqYS9zaWthLW1vbm9zZWFsLTEwNy5odG1sLGRlbW8sLApTaWthLFNlYWxUYXBlIFMs0JPQuNC00YDQvtC40LfQvtC70Y/RhtC40Y8s0JPQtdGA0LzQtdGC0LjQt9Cw0YbQuNGPINGI0LLQvtCyOyDRg9GH0LXQsdC90YvQuSDQv9GA0LjQvNC10YA6IDEg0Lwg0LvQtdC90YLRiyDQvdCwINC8wrIg0YPRgdC70L7QstC90L7QuSDQv9C+0LLQtdGA0YXQvdC+0YHRgtC4LDEsbSwxMCwxMjUwMCxodHRwczovL2thei5zaWthLmNvbS9ydS9zdHJvaXRlbHN0dm8vZ2lkcm9pem9samFjaWphL3Npa2Etc2VhbHRhcGUtcy5odG1sLGRlbW8sLApTaWthLFNpa2FUb3AtMTA5IEVsYXN0byzQk9C40LTRgNC+0LjQt9C+0LvRj9GG0LjRjyzQrdC70LDRgdGC0LjRh9C90LDRjyDQs9C40LTRgNC+0LjQt9C+0LvRj9GG0LjRjywzLGtnLDI4LDIyMDAwLGh0dHBzOi8va2F6LnNpa2EuY29tL3J1L3N0cm9pdGVsc3R2by9yZW1vbnQtaS16YXNoaXRhLWJldG9ubnloLWtvbnN0cnVrY2lqL3Npa2F0b3AtMTA5LWVsYXN0by5odG1sLGRlbW8sLApTaWthLFNpa2FDZXJhbSBQcm8s0J/Qu9C40YLQvtGH0L3Ri9C5INC60LvQtdC5LNCc0L7Qt9Cw0LjQutCwINC4INC80LXQu9C60LDRjyDQv9C70LjRgtC60LA7INGA0LDRgdGF0L7QtCAy4oCTMyDQutCzL9C8wrIsMi41LGtnLDI1LDg1MDAsaHR0cHM6Ly9rYXouc2lrYS5jb20vZGFtL2Rtcy9rejAxL3kvUERTLVNpa2FDZXJhbS1Qcm8tS1oucGRmI3BhZ2U9MixkZW1vLCwKS25hdWYs0KHQsNGC0LXQvdCz0LjQv9GBLNCo0L/QsNC60LvRkdCy0LrQsCwi0KTQuNC90LjRiNC90L7QtSDRiNC/0LDQutC70LXQstCw0L3QuNC1INGB0LvQvtC10LwgMCwy4oCTNSDQvNC8OyDQtNCw0L3QvdGL0LUg0YLQtdGF0LvQuNGB0YLQsCDQoNCkLCDRgdCy0LXRgNC40YLRjCDQvNC10YHRgtC90YPRjiDRhNCw0YHQvtCy0LrRgyIsMSxrZywyNSw0OTAwLGh0dHBzOi8vd3d3LmtuYXVmLnJ1L3VwbG9hZC9pYmxvY2svZGQxL3JudHFzbjUxbXp5OGdpeWt5d3JycWw0MWhkYnhkZThzLzEyLUlMLUtOQVVGX1NhdGVuZ2lwcy1fMThfMDdfMjAyNV8tdjAyLVByZXZpZXcucGRmLGRlbW8sLApLbmF1ZizQk9Ch0J8tSDIs0JPQuNC/0YHQvtC60LDRgNGC0L7QvSwi0JLQu9Cw0LbQvdGL0LUg0L/QvtC80LXRidC10L3QuNGPINGBINCy0LXQvdGC0LjQu9GP0YbQuNC10Lkg0Lgg0LPQuNC00YDQvtC40LfQvtC70Y/RhtC40LXQuTsg0LvQuNGB0YIgMjUwMMOXMTIwMMOXMTIsNSDQvNC8OyAzINC8wrIg0L3QsCDQu9C40YHRgjsg0LHQtdC3INGA0LDRgdC60YDQvtGPIiwwLjMzMzMzMyxwY3MsMSw1OTAwLGh0dHBzOi8va25hdWYuY29tL3J1LUtaL3AvcHJvZHVrdC9naXBzb3ZheWEtc3Ryb2l0ZWxuYXlhLXBsaXRhLXZsYWdvc3RveWtheWEtZ3NwLWgyLTEwMDA0XzAyNjgsZGVtbywsCktuYXVmLNCk0LvRjdGF0LXQvdC00LjRhdGCLNCT0LjQtNGA0L7QuNC30L7Qu9GP0YbQuNGPLCLQk9C40LTRgNC+0LjQt9C+0LvRj9GG0LjRjyDQv9C+0LQg0L/Qu9C40YLQutGDOyDQvtCx0YnQuNC5INGA0LDRgdGF0L7QtCAwLDfigJMxLDAg0LrQsy/QvMKyINCz0LvQsNC00LrQvtC1INC+0YHQvdC+0LLQsNC90LjQtTsgMCw54oCTMSw0INC/0L7RgNC40YHRgtC+0LUiLDEsa2csNSwxNTAwMCxodHRwczovL3d3dy5rbmF1Zi5rei91cGxvYWRzL2RvY3VtZW50cy8yL2M0YmIzM2Q2NjJhYjJkZTg5ZWFhNDljNGRhYjE5OWIzLnBkZixkZW1vLCwKS25hdWYs0KPQvdC40YTQu9C+0YIs0KjQv9Cw0LrQu9GR0LLQutCwLCLQktC90YPRgtGA0LXQvdC90LjQtSDRgNCw0LHQvtGC0Ys7INGI0LLRiyDQv9C10YDQtdCz0L7RgNC+0LTQvtC6IDAsNSDQutCzL9C8wrI7INC/0L7RgtC+0LvQutC+0LIgMCwzINC60LMv0LzCsiIsMC41LGtnLDI1LDEyNTAwLGh0dHBzOi8va25hdWYuY29tL3J1LUtaL3AvcHJvZHVrdC9rbmF1Zi11bmlmbG90LTEwMTMyXzAyNjgsZGVtbywsCktuYXVmLNCQ0LrRg9GB0YLQuEtOQVVGLNCX0LLRg9C60L7QuNC30L7Qu9GP0YbQuNGPLNCX0LLRg9C60L7QuNC30L7Qu9GP0YbQuNGPOyDRgtC+0LvRidC40L3QsCA1MCDQvNC8LDEsbTIsMTIsMTUyMDAsaHR0cHM6Ly9rbmF1Zi5jb20vcnUtS1osZGVtbywsCktuYXVmLNCi0LXQv9C70L5LTkFVRizQotC10L/Qu9C+0LjQt9C+0LvRj9GG0LjRjyzQotC10L/Qu9C+0LjQt9C+0LvRj9GG0LjRjzsg0YLQvtC70YnQuNC90LAgNTAg0LzQvCwxLG0yLDEyLDE1NTAwLGh0dHBzOi8va25hdWYuY29tL3J1LUtaLGRlbW8sLApDZXJlc2l0LENFIDQwLNCX0LDRgtC40YDQutCwLNCS0L7QtNC+0YHRgtC+0LnQutCw0Y8g0LfQsNGC0LjRgNC60LA7INGI0LLRiyAx4oCTOCDQvNC8OyDRgNCw0YHRhdC+0LQg0LfQsNCy0LjRgdC40YIg0L7RgiDRgNCw0LfQvNC10YDQvtCyINC/0LvQuNGC0LrQuCDQuCDRiNCy0LAsMC40LGtnLDIsMzkwMCxodHRwczovL2t6LmNlcmVzaXQuY29tL3Byb2R1a3R5L3BsaXRvY25hamEtb2JsaWNvdmthL3phdGlya2ktZGxqYS1zdm92L3Byb2R1a3R5Lmh0bWwvY2VyZXNpdC1jZS00MC9TQVBfMDIwMVNHQzAxM005Lmh0bWwsZGVtbywsCkNlcmVzaXQsQ0wgNTEs0JPQuNC00YDQvtC40LfQvtC70Y/RhtC40Y8s0K3Qu9Cw0YHRgtC40YfQvdCw0Y8g0LPQuNC00YDQvtC40LfQvtC70Y/RhtC40Y8g0LLQu9Cw0LbQvdGL0YUg0L/QvtC80LXRidC10L3QuNC5INCy0L3Rg9GC0YDQuCDQt9C00LDQvdC40LksMS40LGtnLDUsMTE1MDAsaHR0cHM6Ly9rei5jZXJlc2l0LmNvbS9wcm9kdWt0eS9naWRyb2l6b2xqYWNpamEvZWxhc3RpY255ZS1zb3N0YXZ5L3Byb2R1a3R5Lmh0bWwvY2VyZXNpdC1jbC01MS9TQVBfMDIwMVNLQzAxM1IwLmh0bWwsZGVtbywsCkNlcmVzaXQsQ1QgMTYs0JPRgNGD0L3RgtC+0LLQutCwLNCT0YDRg9C90YLQvtCy0LDQvdC40LUg0L/QvtC0INC00LXQutC+0YDQsNGC0LjQstC90YPRjiDRiNGC0YPQutCw0YLRg9GA0LrRgywwLjI1LGwsMTAsMTI1MDAsaHR0cHM6Ly9rei5jZXJlc2l0LmNvbS9wcm9kdWt0eS91dGVwbGVuaWUtZmFzYWRvdi9ncnVudG92a2EvcHJvZHVrdHkuaHRtbC9jZXJlc2l0LWN0LTE2L1NBUF8wMjAxSUdDMDE0RTguaHRtbCxkZW1vLCwKQ2VyZXNpdCxDTSAxNyzQn9C70LjRgtC+0YfQvdGL0Lkg0LrQu9C10Lks0KPQutC70LDQtNC60LAg0L/Qu9C40YLQutC4LDQsa2csMjUsMTE1MDAsaHR0cHM6Ly9rei5jZXJlc2l0LmNvbS8sZGVtbywsCkNlcmVzaXQsQ04gNjks0J3QsNC70LjQstC90L7QuSDQv9C+0Lss0JLRi9GA0LDQstC90LjQstCw0L3QuNC1INC/0L7Qu9CwINCy0L3Rg9GC0YDQuCDRgdGD0YXQuNGFINC/0L7QvNC10YnQtdC90LjQuTsg0YHQu9C+0LkgM+KAkzE1INC80LwsOCxrZywyNSw2NTAwLGh0dHBzOi8va3ouY2VyZXNpdC5jb20vcHJvZHVrdHkvdXN0cm9qc3R2by1wb2xvdi9yb3ZuaXRlbGktZGxqYS1wb2xhL3Byb2R1a3R5Lmh0bWwvY2VyZXNpdC1jbi02OS9TQVBfMDIwMVRBQzAxM1owLmh0bWwsZGVtbywsCg=='
icon = Image.new('RGB',(128,128),'#103B72')
d = ImageDraw.Draw(icon)
d.rounded_rectangle((2,2,125,125),25,outline='#C5D6E9',width=2)
d.polygon([(22,35),(64,15),(106,35),(64,65)],fill='#164C85')
d.polygon([(22,94),(22,35),(64,65),(106,35),(106,94),(88,94),(88,69),(64,87),(40,69),(40,94)],fill='#EAF6FF')
d.line([(22,35),(64,65),(106,35)],fill='#75CFFF',width=2)
st.set_page_config(page_title='Metria.AI — Material Intelligence',page_icon=icon,layout='wide')
S=st.session_state
if 'lang' not in S: S.lang='ru'
if 'history' not in S: S.history=[]
if 'estimate' not in S: S.estimate=[]
if 'epoch' not in S: S.epoch=0
if 'results' not in S: S.results={}
if 'chat' not in S: S.chat=[]
storage_slot=st.empty()
storage=components.declare_component('metria_storage_v3',path=str(ROOT/'storage_component'))
if not S.get('storage_ready',False):
    with storage_slot:
        restored=storage(ready=False,state={},key='metria_storage',default=None)
    if restored is None:
        st.caption('Загрузка / Жүктелуде…')
        st.stop()
    if restored.get('error'):
        S.storage_failed=True
    else:
        data=restored.get('state',{})
        for k in ('history','estimate','chat','results','lang','project_budget'):
            if k in data and isinstance(data[k],type(S.get(k,0.0))): S[k]=data[k]
    S.storage_ready=True
    st.rerun()
if S.get('storage_failed'): st.warning('Локальное сохранение недоступно / Жергілікті сақтау қолжетімсіз')
def t(ru,kz): return kz if S.lang=='kz' else ru
pages={'home':t('Главная','Басты бет'),'selection':t('Подбор материалов','Материалдарды таңдау'),'compare':t('Сравнение материалов','Материалдарды салыстыру'),'calculator':t('Калькуляторы','Калькуляторлар'),'estimate':t('Составление сметы','Смета жасау'),'library':t('Библиотека материалов','Материалдар кітапханасы'),'assistant':t('ИИ-консультант','ЖИ-кеңесші'),'history':t('История','Тарих')}
icons=dict(zip(pages,['◈','🧱','⚖️','📐','📋','📦','✦','📁']))
page=st.query_params.get('page','home')
if page not in pages: page='home'
def go(p):
    S.epoch+=1
    st.query_params['page']=p
st.markdown('''<style>.block-container{max-width:1400px;padding-top:2rem}.stApp{background:#EDF4FC}[data-testid="stSidebar"]{background:#FFFFFF;border-right:1px solid #C5D6E9}.hero{background:linear-gradient(120deg,#FFFFFF,#EDF4FC);border:1px solid #C5D6E9;border-left:4px solid #0965D8;border-radius:16px;padding:22px 28px;margin-bottom:12px}.hero h1{font-size:clamp(26px,3vw,42px);margin:5px 0}.orange{color:#0965D8}.subtitle{color:#45617F}.stButton button{width:100%;min-height:44px;border-radius:10px}.stButton button:hover{border-color:#0965D8;color:#0965D8}.footer{text-align:center;color:#45617F;font-size:12px;padding:24px}
.metria-logo{width:72px;border-radius:18px;margin:8px 0;display:block}.metria-logo.animated{animation:metriaPulse 3s ease-in-out infinite}@keyframes metriaPulse{0%,100%{transform:translateY(0);filter:drop-shadow(0 0 3px #0965D850)}50%{transform:translateY(-5px);filter:drop-shadow(0 0 15px #0965D8aa)}}
@media(prefers-reduced-motion:reduce){.metria-logo.animated{animation:none}}
.module-head{padding:26px 30px;background:linear-gradient(120deg,#E2EDFA,#EDF4FC 65%);border:1px solid #C5D6E9;border-radius:18px;margin-bottom:20px}.module-head h1{font-size:clamp(24px,4vw,40px);margin:8px 0}.module-code{color:#0965D8;font-size:12px;letter-spacing:3px}.module-head p{color:#45617F;margin:0}.st-key-result_panel,[data-testid="stForm"]{border:1px solid #C5D6E9!important;border-radius:16px!important;background:#FFFFFF;padding:20px!important}[data-testid="stMetric"]{background:#E2EDFA;border:1px solid #C5D6E9;border-radius:14px;padding:16px;border-top:3px solid #0965D8}[data-testid="stMetricValue"]{color:#0965D8}[data-testid="stChatMessage"]{border:1px solid #C5D6E9;border-radius:14px;background:#FFFFFF;margin:8px 0}[data-testid="stExpander"]{border:1px solid #C5D6E9;border-radius:12px}.stDownloadButton button{border-radius:10px}.stButton button[kind="primary"]{background:linear-gradient(110deg,#087ECF,#0755D8);color:#FFFFFF;font-weight:700}.stTextInput input,.stTextArea textarea{border-radius:10px}.material-card{background:#E2EDFA;border:1px solid #C5D6E9;border-top:3px solid #0965D8;border-radius:14px;padding:16px;min-height:150px;margin-bottom:12px}.material-card h3{margin:6px 0;font-size:20px}.material-card small{color:#0965D8}.material-card p{color:#45617F;margin:5px 0}.material-card .status{font-size:12px;color:#45617F}
</style><style>
.stApp,[data-testid="stMain"]{color:#102C50}.stApp{background:linear-gradient(135deg,#F5F8FD,#E3EDF9)}[data-testid="stHeader"]{background:rgba(244,248,253,.88)}[data-testid="stSidebar"]{background:linear-gradient(160deg,#FFFFFF,#EAF2FC);box-shadow:5px 0 24px #244E7910}.hero{background:radial-gradient(ellipse at 95% 0%,#BBDDFB,transparent 65%),linear-gradient(110deg,#FFFFFF,#E8F2FF);box-shadow:0 10px 32px #244E7915;padding:30px;border-radius:22px}.hero h1,.module-head h1{color:#102C50;letter-spacing:-.035em}.stButton button[kind="secondary"]{background:#FFFFFF;border:1px solid #CAD9EA;color:#173A63;box-shadow:0 3px 8px #244E790A}.stButton button[kind="primary"]{background:linear-gradient(110deg,#078DDC,#0755D8);color:#FFFFFF;border:0;box-shadow:0 5px 14px #0755D833}.stButton button[kind="primary"]:hover{color:#FFFFFF}.stButton button[kind="primary"] p{color:#FFFFFF}.module-head,.work-panel,[data-testid="stMetric"]{border-radius:18px!important}.stTextInput input,.stTextArea textarea{color:#102C50}.metria-logo{box-shadow:0 8px 20px #0755D82B}
</style>''',unsafe_allow_html=True)
if page!='home':
    st.markdown("""<style>
    .module-head{position:relative;overflow:hidden;box-shadow:0 12px 35px #244E7918;background:repeating-linear-gradient(135deg,transparent 0 24px,#0965D808 24px 25px),linear-gradient(110deg,#E2EDFA,#E2EDFA 72%);border-left:5px solid #0965D8}
    [data-testid="stMetric"]{background:linear-gradient(145deg,#FFFFFF,#EDF4FC);border:1px solid #C5D6E9;border-top:3px solid #0965D8;padding:18px;border-radius:14px;min-width:0}
    [data-testid="stMetricValue"]{color:#0965D8;font-weight:700}
    [data-testid="stVerticalBlockBorderWrapper"]{border-radius:16px;background:#FFFFFF;transition:box-shadow .2s}
    [data-testid="stVerticalBlockBorderWrapper"]:hover{box-shadow:0 4px 22px #0965D814}
    [data-testid="stChatMessage"]{background:#EDF4FC;border:1px solid #C5D6E9;border-radius:16px;padding:16px}
    [data-testid="stExpander"]{background:#E2EDFA;border-radius:12px}
    [data-testid="stForm"]{padding:24px;background:#FFFFFF;border-radius:16px;border:1px solid #C5D6E9}
    .st-key-result_panel{border-left:3px solid #0965D8;padding:20px;background:#EDF4FC;border-radius:12px}
    @keyframes metriaEnter{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
    @media(prefers-reduced-motion:no-preference){.module-head,.st-key-result_panel{animation:metriaEnter .35s ease-out}}
    @media(max-width:600px){.module-head{padding:18px}.st-key-result_panel{padding:10px}[data-testid="stMetric"]{padding:10px}}
    </style>""",unsafe_allow_html=True)
with st.sidebar:
    logo=io.BytesIO(); icon.save(logo,format='PNG')
    st.markdown(f'<img class="metria-logo {"animated" if page=="home" else ""}" src="data:image/png;base64,{base64.b64encode(logo.getvalue()).decode()}" alt="Metria"/>',unsafe_allow_html=True)
    st.markdown('<h2>METRIA<span class="orange">.AI</span></h2>',unsafe_allow_html=True)
    st.caption('MATERIAL INTELLIGENCE')
    chosen=st.radio('RU / KZ',['ru','kz'],format_func=lambda x:'Русский' if x=='ru' else 'Қазақша',index=0 if S.lang=='ru' else 1,horizontal=True)
    if chosen!=S.lang:
        S.lang=chosen; st.rerun()
    for p,label in pages.items(): st.button(icons[p]+' '+label,key='nav_'+p,on_click=go,args=(p,),type='primary' if p==page else 'secondary',width='stretch')
    st.caption('ARCH X • АЖиОЗ 25-2')

@st.cache_data
def load(csv_bytes):
    return pd.read_csv(io.BytesIO(csv_bytes),encoding='utf-8-sig',dtype=str,keep_default_na=False)
try:
    db=load((ROOT/'materials.csv').read_bytes())
    if len(db)<34:
        db=load(base64.b64decode(CATALOG_BACKUP))
        print('METRIA: using bundled catalog backup', flush=True)
except Exception:
    db=load(base64.b64decode(CATALOG_BACKUP))
catmap={'Штукатурка':'Сылақ','Шпаклёвка':'Тығыздағыш қоспа','Гипсокартон':'Гипсокартон','Плиточный клей':'Тақташа желімі','Грунтовка':'Астар','Гидроизоляция':'Гидрооқшаулау','Герметик':'Герметик'}
purposemap={'Выравнивание стен':'Қабырғаларды тегістеу','Заделка стыков':'Жіктерді бітеу','Внутренняя отделка':'Ішкі әрлеу','Укладка плитки':'Тақташа төсеу','Подготовка основания':'Негізді дайындау','Защита минеральных оснований':'Минералды негіздерді қорғау','Герметизация и склеивание':'Тығыздау және желімдеу'}
def fmt(n, decimals=3):
    return f"{n:,.{decimals}f}".rstrip("0").rstrip(".").replace(",", " ").replace(".", ",") if decimals else f"{n:,.0f}".replace(",", " ")

def unit_label(u):
    return {'kg':t('кг','кг'),'l':t('л','л'),'pcs':t('шт.','дана'),'m2':'м²','m':'м'}.get(u,u)
def catalog_table(frame):
    st.dataframe(display(frame),hide_index=True,width='stretch',column_config={t('Источник','Дереккөз'):st.column_config.LinkColumn(t('Источник','Дереккөз'),display_text=t('Открыть','Ашу')),t('Источник цены','Баға дереккөзі'):st.column_config.LinkColumn(t('Источник цены','Баға дереккөзі'))})
def display(frame):
    f=frame.copy().drop(columns=['price_source','price_date'])
    if S.lang=='kz':
        f['category']=f.category.map(lambda x:catmap.get(x,x)); f['purpose']=f.purpose.map(lambda x:purposemap.get(x,x))
    f['verification_status']=f.verification_status.map(lambda x:t('Учебные данные','Оқу деректері'))
    f['unit']=f.unit.map(unit_label)
    f['price_kzt']=f.price_kzt.map(lambda x: ('≈ '+x) if x else t('Уточнить','Нақтылау'))
    f['consumption']=f.consumption.map(lambda x: x if x else t('По условиям / уточнить','Шартқа сай / нақтылау'))
    for c in ['source_url']: f[c]=f[c].replace('',None)
    f=f.replace('',t('Нет данных','Дерек жоқ'))
    names=[t('Бренд','Бренд'),t('Материал','Материал'),t('Категория','Санат'),t('Назначение','Мақсаты'),t('Расход на м²','м² шығыны'),t('Единица','Өлшем'),t('Упаковка','Қаптама'),t('Цена, ₸','Баға, ₸'),t('Источник','Дереккөз'),t('Проверка','Тексеру')]
    f=f.rename(columns={'price_source':t('Источник цены','Баға дереккөзі'),'price_date':t('Дата цены','Баға күні')})
    return f.rename(columns=dict(zip(['brand','name','category','purpose','consumption','unit','package_size','price_kzt','source_url','verification_status'],names)))
def save(title,body):
    S.history.append({'time':datetime.now().strftime('%Y-%m-%d %H:%M'),'title':title,'body':body})
    S.results[page]=body

def ask(prompt):
    try:
        key=st.secrets.get('GEMINI_API_KEY','')
        if not key: raise ValueError('missing key')
        client=genai.Client(api_key=key)
        model=st.secrets.get('GEMINI_MODEL','gemini-2.5-flash')
        system='You are Metria.AI, an educational construction materials assistant. Answer in '+('Kazakh' if S.lang=='kz' else 'Russian')+'. All catalog numerical values are illustrative educational assumptions, not verified product specifications. Use them for demo calculations and explicitly label results as educational. Manufacturer links are references only, not evidence for demo numbers. Never invent prices, consumption, standards, durability or sources. All catalog prices are fictional demonstration prices, not quotes. Missing consumption must be supplied by the user or confirmed technical sheet. Ask for missing task, area, budget and conditions when relevant. Explain limitations, pros and cons, and advise checking official technical sheets. Do not give structural safety approval. Avoid unnecessary greetings and categorical technical claims; distinguish moisture resistance from waterproofing. Use localized units and status labels. Catalog:\n'+db.to_csv(index=False)
        with st.spinner(t('Анализируем…','Талдау жүріп жатыр…')):
            config=types.GenerateContentConfig(system_instruction=system)
            try:
                answer=client.models.generate_content(model=model,contents=prompt,config=config).text
            except Exception as first_error:
                if str(getattr(first_error,'code','')) != '404':
                    raise
                candidates=[]
                for item in client.models.list():
                    name=(item.name or '').removeprefix('models/')
                    actions=getattr(item,'supported_actions',None) or []
                    if 'generateContent' not in actions or not name.startswith('gemini-'):
                        continue
                    if any(x in name for x in ('image','audio','tts','live','embedding','robotics','computer-use','deep-research','customtools')):
                        continue
                    if name != str(model).removeprefix('models/'):
                        candidates.append(name)
                candidates.sort(key=lambda n: ('flash' not in n, 'preview' in n or 'experimental' in n or '-exp' in n, 'lite' in n, n))
                print('GEMINI AVAILABLE TEXT MODELS:', candidates, flush=True)
                answer=None
                for candidate in candidates[:8]:
                    try:
                        answer=client.models.generate_content(model=candidate,contents=prompt,config=config).text
                        if answer:
                            print('GEMINI MODEL USED:', candidate, flush=True)
                            break
                    except Exception as fallback_error:
                        print('GEMINI FALLBACK:', candidate, getattr(fallback_error,'code',None), flush=True)
                        if str(getattr(fallback_error,'code','')) not in ('404','429','503'):
                            raise
                if not answer:
                    raise first_error
        if not answer: raise ValueError('empty response')
        answer=answer.replace('KZT','₸').replace('verified',t('проверено','тексерілген'))
        save(pages[page],answer)
    except Exception as e:
        code = getattr(e, 'code', None)
        status = getattr(e, 'status', None)
        print('GEMINI ERROR:', type(e).__name__, code, status, flush=True)
        st.error(t('Ошибка Gemini. Подробности в Logs.', 'Gemini қатесі. Толығырақ Logs бөлімінде.'))

def downloads(body,key):
    body=t('Учебный расчёт: демонстрационные данные, не для закупки.','Оқу есебі: демонстрациялық деректер.')+'\n'+body
    left,right=st.columns(2)
    with left: st.download_button('↓ TXT',body,file_name='metria_report.txt',key='txt_'+key,width='stretch')
    try:
        pdf=make_pdf(body)
        with right: st.download_button('↓ PDF',pdf,file_name='metria_report.pdf',mime='application/pdf',key='pdf_'+key,width='stretch')
    except Exception as e:
        print('PDF ERROR:',type(e).__name__,str(e),flush=True)
        with right: st.caption(t('PDF недоступен, используйте TXT.','PDF қолжетімсіз, TXT пайдаланыңыз.'))

if page=='home':
    st.markdown(f'<div class="hero"><div class="orange">ARCH X / INDUSTRIAL INTELLIGENCE</div><h1>{t("Строй разумно.","Ақылмен сал.")} <span class="orange">{t("Рассчитывай точно.","Дәл есепте.")}</span></h1><div class="subtitle">{t("Подбор, сравнение и расчёт строительных материалов.","Құрылыс материалдарын таңдау, салыстыру және есептеу.")}</div></div>',unsafe_allow_html=True)
    campus=components.declare_component('metria_campus',path=str(ROOT/'campus_component'))
    event=campus(lang=S.lang,key=f'campus_{S.epoch}',default=None)
    if isinstance(event,dict) and event.get('page') in pages and event.get('nonce')!=S.get('last_nonce'):
        S.last_nonce=event.get('nonce'); go(event['page']); st.rerun()
    st.subheader(t('Быстрый доступ','Жылдам қол жеткізу'))
    cols=st.columns(3)
    for i,p in enumerate(list(pages)[1:]):
        with cols[i%3]: st.button(icons[p]+' '+pages[p],key='quick_'+p,on_click=go,args=(p,),width='stretch')
else:
    descriptions={'selection':t('Опишите задачу — получите рекомендации из каталога.','Міндетті сипаттап, каталогтан ұсыныстар алыңыз.'),'compare':t('Сопоставьте материалы по назначению и условиям.','Материалдарды мақсаты мен шарттары бойынша салыстырыңыз.'),'calculator':t('Площадь × расход × запас.','Аудан × шығын × қор.'),'estimate':t('Соберите позиции и рассчитайте общий бюджет.','Материалдар тізімін жасап, жалпы бюджетті есептеңіз.'),'library':t('Каталог строительных материалов.','Құрылыс материалдарының каталогы.'),'assistant':t('Задайте вопрос о строительных материалах.','Құрылыс материалдары туралы сұрақ қойыңыз.'),'history':t('Ваши сохранённые результаты.','Сақталған нәтижелеріңіз.')}
    st.markdown(f'<div class="module-head"><div class="module-code">METRIA / 0{list(pages).index(page)} / {pages[page].upper()}</div><h1>{icons[page]} {pages[page]}</h1><p>{descriptions[page]}</p></div>',unsafe_allow_html=True)
    # Industrial X: decorative SVGs are local, no external assets required.
    motifs={
        'selection':'<path d="M30 100 100 60 170 100 100 140Z M30 100v42l70 40 70-40v-42 M100 140v42 M65 80l70 40 M65 120l70-40"/>',
        'compare':'<path d="M25 145V65l55-30 55 30v80l-55 30Z M80 35v140 M25 65l55 30 55-30 M155 145V85l45-25 45 25v60l-45 25Z M200 60v110 M155 85l45 25 45-25"/>',
        'calculator':'<path d="M40 165V35l170 130Z M72 140V88l68 52Z M40 55h15 M40 75h15 M40 95h15 M40 115h15 M40 135h15 M65 165v-12 M90 165v-12 M115 165v-12 M140 165v-12 M165 165v-12"/>',
        'estimate':'<path d="M35 165h200 M50 150V95h35v55 M105 150V65h35v85 M160 150V35h35v115 M45 75l65-35 65-20"/><circle cx="210" cy="45" r="24"/>',
        'library':'<path d="M25 70 125 20 225 70 125 120Z M25 95l100 50 100-50 M25 120l100 50 100-50 M25 145l100 50 100-50 M75 45l100 50 M125 20v100"/>',
        'assistant':'<circle cx="130" cy="105" r="70"/><circle cx="130" cy="105" r="49"/><ellipse cx="130" cy="105" rx="100" ry="30" transform="rotate(-35 130 105)"/><path d="M130 65v80 M90 105h80 M105 80l50 50 M155 80l-50 50"/>',
        'history':'<path d="M40 45h175v135H40Z M30 25h195v30H30Z M90 85h75 M80 115h95 M80 140h95"/><circle cx="205" cy="150" r="30"/><path d="M205 132v18l12 8"/>'}
    st.markdown(f'<div class="ix-marker ix-{page}"><svg viewBox="0 0 260 210" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round">{motifs[page]}</svg><span>INDUSTRIAL X / 0{list(pages).index(page)}</span></div>',unsafe_allow_html=True)
    st.markdown("""<style>
    [data-testid="stMain"]{background:radial-gradient(ellipse at 85% 0%,#B4D9FF88,transparent 40%),linear-gradient(90deg,#5686BA0B 1px,transparent 1px),linear-gradient(#5686BA0B 1px,transparent 1px),#EDF4FC;background-size:auto,32px 32px,32px 32px,auto}
    .module-head{min-height:184px!important;padding:30px 30% 30px 30px!important;border-radius:6px 24px 6px 24px!important;background:linear-gradient(105deg,#FFFFFF,#E2EDFA 70%)!important;border:1px solid #C5D6E9!important;border-left:5px solid #0965D8!important;box-shadow:0 16px 40px #244E7920!important}
    .module-head h1{font-size:clamp(24px,3vw,38px)!important;letter-spacing:-1px}.module-code{font-family:monospace!important;color:#0965D8!important}
    .ix-marker{height:0;position:relative;pointer-events:none;color:#0965D8;z-index:2}.ix-marker svg{position:absolute;right:22px;bottom:14px;width:25%;height:165px;filter:drop-shadow(0 0 9px #0965D855)}.ix-marker span{position:absolute;right:28px;bottom:8px;font:9px monospace;letter-spacing:2px;color:#45617F}
    .work-panel{border-radius:4px 20px 4px 20px!important;border-left:3px solid #0965D8!important;background:linear-gradient(120deg,#EDF4FC,#EDF4FC 75%)!important;box-shadow:0 8px 24px #244E7910}.work-panel small{font-family:monospace}
    [data-testid="stMain"] [data-testid="stMetric"]{border-radius:4px 18px 4px 18px!important;background:linear-gradient(135deg,#FFFFFF,#EDF4FC 65%)!important;box-shadow:0 8px 20px #244E7918;transition:transform .2s,border-color .2s}
    [data-testid="stMain"] [data-testid="stMetricValue"], [data-testid="stMain"] [data-testid="stMetricValue"] * {white-space:normal!important;overflow:visible!important;text-overflow:clip!important;overflow-wrap:anywhere!important;min-width:0!important;font-size:clamp(18px,2vw,30px)!important;line-height:1.2!important}
    [data-testid="stMain"] [data-testid="stMetric"]:hover{transform:translateY(-3px);border-color:#0965D8}
    [data-testid="stMain"] [data-testid="stForm"],[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]{border-radius:5px 20px 5px 20px!important;background:linear-gradient(145deg,#E2EDFA,#EDF4FC)!important;box-shadow:0 10px 30px #244E7910}
    [data-testid="stMain"] .stButton button,[data-testid="stMain"] .stDownloadButton button{border-radius:4px 12px 4px 12px!important;transition:transform .18s,box-shadow .18s}
    [data-testid="stMain"] .stButton button:hover{transform:translateY(-2px);box-shadow:0 5px 18px #0965D833}
    .catalog-art{height:110px!important;background:radial-gradient(ellipse at center,#0965D833,transparent 65%),repeating-linear-gradient(135deg,#E2EDFA 0 14px,#C5D6E9 14px 15px)!important;font-size:56px!important;text-shadow:0 0 18px #0965D877;border:1px solid #C5D6E9;border-radius:4px 14px 4px 14px!important}
    [data-testid="stMain"] [data-testid="stChatMessage"]{border-left:3px solid #0965D8;border-radius:4px 18px 4px 18px;background:linear-gradient(120deg,#E2EDFA,#EDF4FC 70%)}
    [data-testid="stMain"] [data-testid="stExpander"]{border-left:3px solid #0965D8;border-radius:4px 14px 4px 14px}
    @media(prefers-reduced-motion:no-preference){.ix-marker svg{animation:ixfloat 5s ease-in-out infinite}@keyframes ixfloat{50%{transform:translateY(-5px);opacity:.75}}}
    @media(max-width:700px){.module-head{padding:20px!important;min-height:120px!important}.ix-marker{display:none}}
    </style>""",unsafe_allow_html=True)
    st.caption(t('Учебный режим: цены, расход и фасовки — демонстрационные данные, не для закупки.','Оқу режимі: бағалар, шығын және қаптама — демонстрациялық деректер.'))
    def panel(code, title, desc):
        st.markdown(f'<div class="work-panel"><small>{html.escape(code)}</small><h3>{html.escape(title)}</h3><p>{html.escape(desc)}</p></div>',unsafe_allow_html=True)
    st.markdown("""<style>.work-panel{padding:18px;border:1px solid #C5D6E9;border-radius:14px;background:linear-gradient(145deg,#EDF4FC,#FFFFFF);margin-bottom:8px}.work-panel small{color:#0965D8;letter-spacing:2px}.work-panel h3{margin:8px 0;padding:0}.work-panel p{color:#45617F;margin:0;font-size:14px}.catalog-art{height:84px;border-radius:10px;background:repeating-linear-gradient(135deg,#EDF4FC 0 14px,#C5D6E9 14px 15px);display:flex;align-items:center;justify-content:center;font-size:40px;color:#0965D8}.module-head{padding:18px 26px;margin-bottom:8px}.module-head h1{font-size:32px}</style>""",unsafe_allow_html=True)
    if page=='library':
        a,b,c=st.columns(3)
        a.metric(t('Материалы','Материалдар'),len(db)); b.metric(t('Бренды','Брендтер'),db.brand.nunique()); c.metric(t('Категории','Санаттар'),db.category.nunique())
        filters=st.columns([2,1]); q=filters[0].text_input(t('Поиск','Іздеу')); f=db[db.astype(str).apply(lambda r:q.casefold() in ' '.join(r).casefold(),axis=1)] if q else db
        categories=sorted(f.category.unique())
        chosen_cat=filters[1].selectbox(t('Категория','Санат'),['']+categories,format_func=lambda x:(catmap.get(x,x) if S.lang=='kz' else x) if x else t('Все категории','Барлық санаттар'))
        if chosen_cat: f=f[f.category==chosen_cat]
        st.caption(t('Найдено: ','Табылды: ')+str(len(f)))
        for start in range(0,len(f),3):
            cols=st.columns(3)
            for col, record in zip(cols,f.iloc[start:start+3].to_dict('records')):
                category=str(record.get('category',''))
                purpose=str(record.get('purpose',''))
                if S.lang=='kz':
                    category=catmap.get(category,category)
                    purpose=purposemap.get(purpose,purpose)
                with col:
                    with st.container(border=True):
                        glyph={'Штукатурка':'▧','Шпаклёвка':'▤','Гипсокартон':'▱','Плиточный клей':'▦','Грунтовка':'◉','Гидроизоляция':'◈','Герметик':'▰'}.get(record.get('category'),'⬡')
                        st.markdown(f'<div class="catalog-art">{glyph}</div>',unsafe_allow_html=True)
                        st.caption(category)
                        st.subheader(str(record.get('brand',''))+' '+str(record.get('name','')))
                        st.write(purpose)
                        st.caption(t('Расход / упаковка','Шығын / қаптама')+': '+str(record.get('consumption') or '—')+' / '+str(record.get('package_size') or '—')+' '+unit_label(record.get('unit','')))
                        st.caption(t('Учебные данные','Оқу деректері'))
                        st.write(t('Цена, ₸: ','Баға, ₸: ')+('≈ '+record['price_kzt'] if record.get('price_kzt') else t('Уточнить','Нақтылау')))
                        url=str(record.get('source_url',''))
                        if url.startswith('https://'): st.link_button(t('Источник','Дереккөз'),url)
        with st.expander(t('Все характеристики','Барлық сипаттамалар')): catalog_table(f)
    elif page=='selection':
        left,right=st.columns([3,2])
        with right:
            panel(t('01 / ЗАДАЧА','01 / МІНДЕТ'),t('Что указать','Не көрсету керек'),t('Опишите работу, основание и влажность.','Жұмысты, негізді және ылғалдылықты сипаттаңыз.'))
            panel(t('02 / КАТАЛОГ','02 / КАТАЛОГ'),t('Подбор из каталога','Каталогтан таңдау'),t('ИИ учитывает доступные характеристики и бюджет.','ЖИ қолжетімді сипаттамалар мен бюджетті ескереді.'))
        with left, st.form('select'):
            task=st.text_area(t('Задача','Міндет'),height=140)
            x,y=st.columns(2)
            area=x.number_input(t('Площадь, м²','Аудан, м²'),min_value=0.0)
            budget=y.number_input(t('Бюджет, ₸ (0 — неизвестен)','Бюджет, ₸ (0 — белгісіз)'),min_value=0.0)
            conditions=st.text_input(t('Условия эксплуатации','Пайдалану шарттары'))
            submit=st.form_submit_button(t('Подобрать','Таңдау'),type='primary',width='stretch')
        if submit:
            if task.strip(): ask(f'Task: {task}; area m2: {area or "unknown"}; budget KZT: {budget or "unknown"}; conditions: {conditions or "unknown"}')
            else: st.warning(t('Опишите задачу','Міндетті сипаттаңыз'))
    elif page=='compare':
        panel(t('СРАВНЕНИЕ','САЛЫСТЫРУ'),t('Сравнительная лаборатория','Салыстыру зертханасы'),t('Выберите материалы для одной задачи.','Бір міндетке арналған материалдарды таңдаңыз.'))
        labels=(db.brand+' '+db.name).tolist(); selected=st.multiselect(t('Выберите 2–3 материала','2–3 материал таңдаңыз'),labels,max_selections=3,placeholder=t('Выберите материалы','Материалдарды таңдаңыз'))
        if selected:
            cols=st.columns(len(selected))
            for col,name in zip(cols,selected):
                with col:
                    with st.container(border=True):
                        row=db[(db.brand+' '+db.name)==name].iloc[0]
                        st.caption(str(row['brand'])); st.subheader(name)
                        st.write(str(row['purpose']))
                        st.metric(t('Цена, ₸','Баға, ₸'),('≈ '+row['price_kzt']) if row['price_kzt'] else t('Уточнить','Нақтылау'))
                        st.caption(t('Расход','Шығын')+': '+(row['consumption'] or '—')+' '+unit_label(row['unit'])+'/м²')
            catalog_table(db[(db.brand+' '+db.name).isin(selected)])
        conditions=st.text_input(t('Задача и условия','Міндет және шарттар'))
        if st.button(t('Сравнить с ИИ','ЖИ арқылы салыстыру'),disabled=len(selected)<2): ask('Compare '+', '.join(selected)+'; task and conditions: '+conditions)
    elif page=='calculator':
        left,right=st.columns([1,1],gap='large')
        with left:
            panel(t('ВВОД / 01','ЕНГІЗУ / 01'),t('Параметры','Параметрлер'),t('Введите данные материала.','Материал деректерін енгізіңіз.'))
            labels=(db.brand+' '+db.name).tolist()
            material=st.selectbox(t('Материал','Материал'),labels+[t('Другой','Басқа')])
            match=db[(db.brand+' '+db.name)==material]
            r=match.iloc[0].to_dict() if len(match) else {}
            def num(k):
                try: return max(0.0,float(r.get(k,0)))
                except (ValueError,TypeError): return 0.0
            units=['kg','l','pcs','m2','m']
            u=r.get('unit','kg'); prefix=page+'_'+material
            a=st.number_input(t('Площадь, м²','Аудан, м²'),min_value=0.0)
            unit=st.selectbox(t('Единица расхода','Шығын бірлігі'),units,format_func=unit_label,index=units.index(u) if u in units else 0,key=prefix+'_unit')
            rate=st.number_input(t('Расход на м²','м² шығыны')+', '+unit_label(unit)+'/м²',min_value=0.0,value=num('consumption') if unit==u else 0.0,format='%.3f',key=prefix+unit+'_rate')
            pack=st.number_input(({'kg':t('Вес упаковки, кг','Қаптама салмағы, кг'),'l':t('Объём упаковки, л','Қаптама көлемі, л'),'pcs':t('Количество в упаковке, шт.','Қаптамадағы саны, дана'),'m2':t('Площадь упаковки, м²','Қаптама ауданы, м²'),'m':t('Длина в упаковке, м','Қаптамадағы ұзындық, м')}[unit]),min_value=0.0,value=num('package_size') if unit==u else 0.0,key=prefix+unit+'_pack')
            reserve=st.number_input(t('Запас, %','Қор, %'),min_value=0.0,max_value=100.0)
            price=st.number_input(t('Цена упаковки, ₸','Қаптама бағасы, ₸'),min_value=0.0,value=num('price_kzt') if unit==u else 0.0,key=prefix+unit+'_price')
            source=st.text_input(t('Справочная ссылка производителя','Өндірушінің анықтамалық сілтемесі'),value=r.get('source_url',''),key=prefix+'_source')
            st.caption(t('Цена и расход — учебные значения; ссылка не подтверждает эти числа.','Баға мен шығын — оқу мәндері; сілтеме бұл сандарды растамайды.'))
            st.caption(r.get('purpose',''))
            if not num('consumption') or not num('package_size'): st.info(t('Недостающие значения можно ввести вручную по техническому листу.','Жетіспейтін мәндерді техникалық парақ бойынша қолмен енгізіңіз.'))
            st.caption(t('Проверьте условия расхода и фасовку. Цена ориентировочная; поля можно изменить.','Шығын шарттары мен қаптаманы тексеріңіз. Баға шамамен берілген; мәндерді өзгертуге болады.'))
        with right:
            panel(t('РЕЗУЛЬТАТ / 02','НӘТИЖЕ / 02'),t('Результат расчёта','Есеп нәтижесі'),t('Количество, упаковки и стоимость.','Мөлшер, қаптама және құны.'))
            st.latex(r'Q=S\times q\times(1+r/100)')
            if a>0 and rate>0 and pack>0:
                qty=a*rate*(1+reserve/100); packs=math.ceil(qty/pack); total=packs*price
                m1,m2=st.columns(2)
                m3=st.container()
                m1.metric(t('Количество','Мөлшер'),f'{fmt(qty)} {unit_label(unit)}'); m2.metric(t('Упаковки','Қаптама'),packs)
                m3.metric(t('Стоимость, ₸','Құны, ₸'),f'{fmt(total,2)} ₸' if price else '—')
                st.caption(t('Заполнение закупленных упаковок','Сатып алынған қаптамалардың толуы'))
                st.progress(min(1.0,qty/(packs*pack)))
                body=f'{material}\n{a} × {rate} × (1 + {reserve}/100) = {fmt(qty)} {unit_label(unit)}\n{t('Округление вверх','Жоғары дөңгелектеу')}: {fmt(qty)} / {fmt(pack)} = {packs}\n'+(f'{packs} × {price} = {fmt(total,2)} ₸' if price else t('Цена неизвестна','Баға белгісіз'))+'\n'+t('Справочная ссылка (не подтверждает учебные числа): ','Анықтамалық сілтеме (оқу сандарын растамайды): ')+source
                if st.button(t('Сохранить расчёт','Есепті сақтау')): save(pages[page],body)
                if st.button(t('Добавить в смету','Сметаға қосу'),disabled=price<=0): S.estimate.append(dict(material=material,packs=packs,price=price,total=total)); st.success(t('Добавлено','Қосылды')); st.rerun()
                if page=='calculator': downloads(body,'calc')
            else: st.info(t('Введите площадь, расход и фасовку.','Аудан, шығын және қаптаманы енгізіңіз.'))
    elif page=='estimate':
        st.subheader(t('Бюджет проекта','Жоба бюджеті'))
        budget=st.number_input(t('Плановый бюджет, ₸','Жоспарлы бюджет, ₸'),min_value=0.0,value=float(S.get('project_budget',0.0)),key='budget_editor')
        S.project_budget=budget
        for i,r in enumerate(S.estimate):
            r['packs']=S.get(f'est_p_{i}',r['packs'])
            r['price']=S.get(f'est_c_{i}',r['price'])
            r['total']=r['packs']*r['price']
        total=sum(r['packs']*r['price'] for r in S.estimate)
        c1,c2,c3=st.columns(3)
        c1.metric(t('Общая стоимость','Жалпы құны'),f'{fmt(total,2)} ₸')
        c2.metric(t('Позиций','Позициялар'),len(S.estimate))
        c3.metric(t('Остаток бюджета','Бюджет қалдығы'),f'{fmt(budget-total,2)} ₸' if budget else '—')
        if budget: st.progress(min(total/budget,1.0))
        if budget and total>budget: st.warning(t('Бюджет превышен','Бюджеттен асып кетті'))
        if S.estimate:
            st.subheader(t('Ведомость материалов','Материалдар тізімі'))
            for i,r in enumerate(S.estimate):
                with st.container(border=True):
                    st.markdown('**'+r['material']+'**')
                    x,y,z=st.columns(3)
                    r['packs']=x.number_input(t('Упаковки','Қаптама'),min_value=1,value=int(r['packs']),key=f'est_p_{i}')
                    r['price']=y.number_input(t('Цена, ₸','Баға, ₸'),min_value=0.0,value=float(r['price']),key=f'est_c_{i}')
                    r['total']=r['packs']*r['price']
                    z.metric(t('Сумма','Сома'),f"{fmt(r['total'],2)} ₸")
                    if st.button(t('Удалить позицию','Позицияны жою'),key=f'est_del_{i}'):
                        S.estimate.pop(i)
                        for k in list(S.keys()):
                            if k.startswith(('est_p_','est_c_')): del S[k]
                        st.rerun()
            totals=pd.DataFrame(S.estimate).groupby('material')['total'].sum()
            st.subheader(t('Распределение расходов','Шығындар бөлінісі'))
            import altair as alt
            chart_data=totals.rename_axis('material').reset_index()
            chart=alt.Chart(chart_data).mark_arc(innerRadius=65).encode(theta=alt.Theta('total:Q'),color=alt.Color('material:N',scale=alt.Scale(range=['#0965D8','#50BCEB','#244D8A','#86B5E8','#647F9F','#B5C9E3'])),tooltip=['material:N','total:Q']).properties(height=260)
            st.altair_chart(chart,width='stretch')
            total=sum(r['total'] for r in S.estimate)
            downloads('\n'.join(f"{r['material']}: {r['packs']} × {r['price']} = {r['total']} ₸" for r in S.estimate)+f'\n{t("Итого","Барлығы")}: {total} ₸','estimate')
            if st.button(t('Очистить смету','Сметаны тазалау')):
                S.estimate=[]
                for k in list(S.keys()):
                    if k.startswith(('est_p_','est_c_')): del S[k]
                st.rerun()
        else: st.info(t('Добавьте материалы из калькулятора.','Калькулятордан материалдарды қосыңыз.'))
        st.button(t('＋ Добавить материал','＋ Материал қосу'),on_click=go,args=('calculator',),type='primary')
    elif page=='assistant':
        if st.button(t('Очистить диалог','Диалогты тазалау'),disabled=not S.chat and page not in S.results):
            S.chat=[]
            S.results.pop('assistant',None)
            st.rerun()
        if not S.chat:
            panel(t('ИИ / ОНЛАЙН','ЖИ / ОНЛАЙН'),t('Материальный интеллект','Материалдар интеллекті'),t('Спросите о выборе, расходе или свойствах материалов.','Материал таңдау, шығын немесе қасиеттер туралы сұраңыз.'))
            for col,example in zip(st.columns(3),[t('Штукатурка для ванной','Жуынатын бөлмеге сылақ'),t('Как выбрать плиточный клей?','Тақташа желімін қалай таңдау керек?'),t('Как рассчитать расход?','Шығынды қалай есептеу керек?')]):
                with col: st.info(example)
        for message in S.chat:
            with st.chat_message(message['role']): st.markdown(message['text'])
        question=st.chat_input(t('Ваш вопрос','Сұрағыңыз'))
        if question:
            S.chat.append({'role':'user','text':question})
            with st.chat_message('user'): st.markdown(question)
            previous=len(S.history)
            context='\n'.join(m['role']+': '+m['text'] for m in S.chat[-8:])
            with st.chat_message('assistant'):
                ask(context)
                if len(S.history)>previous:
                    answer=S.history[-1]['body']; S.chat.append({'role':'assistant','text':answer}); st.markdown(answer)
        if page in S.results: downloads(S.results[page],page)
    elif page=='history':
        st.caption(t('История хранится в этом браузере.','Тарих осы браузерде сақталады.'))
        x,y=st.columns([2,1]); search=x.text_input(t('Поиск по истории','Тарихтан іздеу')); kinds=sorted({r['title'] for r in S.history}); kind=y.selectbox(t('Раздел','Бөлім'),['']+kinds,format_func=lambda v:v or t('Все разделы','Барлық бөлімдер'))
        st.metric(t('Сохранённые запросы','Сақталған сұраулар'),len(S.history))
        for i,r in reversed(list(enumerate(S.history))):
            if kind and r['title']!=kind: continue
            if search.casefold() not in (r['title']+' '+r['body']).casefold(): continue
            with st.expander(r['time']+' • '+r['title']): st.markdown(r['body']); downloads(r['body'],str(i))
        if st.button(t('Очистить историю','Тарихты тазалау')): S.history=[]; S.results={}; S.chat=[]; st.rerun()
    if page in ('selection','compare') and page in S.results:
        with st.container(key='result_panel'):
            st.caption(t('РЕЗУЛЬТАТ АНАЛИЗА','ТАЛДАУ НӘТИЖЕСІ'))
            st.markdown(S.results[page]); downloads(S.results[page],page)
    st.button(t('← На главную','← Басты бетке'),on_click=go,args=('home',))
st.markdown('<div class="footer">METRIA.AI © 2026 • ARCH X • АЖиОЗ 25-2</div>',unsafe_allow_html=True)

with storage_slot:
    storage(ready=True,state={k:S.get(k,0.0) for k in ('history','estimate','chat','results','lang','project_budget')},key='metria_storage',default=None)
