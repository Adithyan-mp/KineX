# ======================================================
# IMPORT
# ======================================================
import weaviate.classes as wvc

# ======================================================
# PROPERTIES
# ======================================================
properties = [
    wvc.config.Property(
        name="metadata",
        data_type=wvc.config.DataType.OBJECT,
        nested_properties =[
            wvc.config.Property(
                name="doc_name",
                data_type=wvc.config.DataType.TEXT
            ),
            wvc.config.Property(
                name="path",
                data_type=wvc.config.DataType.TEXT
            ),
            wvc.config.Property(
                name="chunk_id",
                data_type=wvc.config.DataType.INT
            ),
            wvc.config.Property(
                name="chunk_size",
                data_type=wvc.config.DataType.INT
            )
        ]
    ),
    wvc.config.Property(
        name="chunk",
        data_type=wvc.config.DataType.TEXT,
        tokenization=wvc.config.Tokenization.LOWERCASE,
        index_filterable=True,
        index_searchable=True
    ),
]

# ======================================================
# COLLECTION CREATION
# ======================================================
def get_collection(client,name="rag"):
    if not client.collections.exists(name):
        client.collections.create(
            name=name,
            generative_config=None,
            properties=properties,
            inverted_index_config=wvc.config.Configure.inverted_index(
                bm25_b=0.7,
                bm25_k1=1.25,
                index_null_state=True,
                index_property_length=True,
                index_timestamps=True,
            )
        )
    collection = client.collections.use(name)
    return collection