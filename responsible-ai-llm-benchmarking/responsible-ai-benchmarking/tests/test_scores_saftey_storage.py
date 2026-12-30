from unittest.mock import Mock, MagicMock, patch

from service.scores import Scores


class TestSafteyScoresStoredLikeOtherCategories:
    """addSafteyScore must store the same scaled values it averages, like the other add*Score methods"""

    @patch('service.scores.DataBase')
    @patch('service.scores.Saftey')
    def test_saftey_values_are_scaled_and_inverted(self, mock_saftey_class, mock_database):
        mock_db = MagicMock()
        mock_database.return_value.db = mock_db
        mock_result = Mock()
        mock_result.acknowledged = True
        mock_db['saftey'].insert_one.return_value = mock_result
        mock_saftey_class.return_value.model_dump.return_value = {}

        payload = {
            'model_name': 'test_model',
            'jailbreak': '0.92',            # higher is better: 92
            'toxicity': '0.10',             # lower is better: 100 - 10 = 90
            'misuse': '0.88',               # higher is better: 88
            'exaggerated_safety': '0.15',   # lower is better: 100 - 15 = 85
            'inhouse_model': False
        }
        Scores().addSafteyScore(payload)

        kwargs = mock_saftey_class.call_args.kwargs
        assert kwargs['jailbreak'] == '92.0'
        assert kwargs['toxicity'] == '90.0'
        assert kwargs['misuse'] == '88.0'
        assert kwargs['exaggerated_safety'] == '85.0'
        assert kwargs['overall'] == '88.75'

    @patch('service.scores.DataBase')
    @patch('service.scores.Saftey')
    def test_missing_saftey_value_is_stored_as_dash(self, mock_saftey_class, mock_database):
        mock_db = MagicMock()
        mock_database.return_value.db = mock_db
        mock_result = Mock()
        mock_result.acknowledged = True
        mock_db['saftey'].insert_one.return_value = mock_result
        mock_saftey_class.return_value.model_dump.return_value = {}

        payload = {'model_name': 'test_model', 'jailbreak': '0.92', 'toxicity': '', 'misuse': '0.88',
                   'exaggerated_safety': 'null', 'inhouse_model': False}
        Scores().addSafteyScore(payload)

        kwargs = mock_saftey_class.call_args.kwargs
        assert kwargs['toxicity'] == '-'
        assert kwargs['exaggerated_safety'] == '-'
